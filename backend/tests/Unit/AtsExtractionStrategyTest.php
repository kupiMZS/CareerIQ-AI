<?php

namespace Tests\Unit;

use App\Models\Resume;
use App\Services\PopplerResumeTextExtractor;
use App\Services\ResumeAtsService;
use App\Services\ResumeParserService;
use Illuminate\Support\Facades\Http;
use Mockery;
use RuntimeException;
use Tests\TestCase;

class AtsExtractionStrategyTest extends TestCase
{
    private function report(): array
    {
        $codes = [
            'contact_email',
            'section_skills',
            'section_education',
            'section_experience',
            'section_skills_content',
            'section_education_content',
            'section_experience_content',
            'quantified_outcome_evidence',
        ];

        return [
            'report_version' => 'ats-v1',
            'score' => null,
            'findings' => array_map(
                fn ($code) => [
                    'code' => $code,
                    'status' => 'not_assessed',
                    'explanation' => 'Synthetic test finding.',
                    'supporting_text' => [],
                    'recommendation' => null,
                ],
                $codes
            ),
            'limitations' => [
                'Synthetic integration test.',
            ],
        ];
    }

    public function test_default_strategy_is_smalot(): void
    {
        config(['ats.pdf_extractor' => 'smalot']);

        $resume = new Resume;

        $parser = Mockery::mock(ResumeParserService::class);

        $parser->shouldReceive('extractText')
            ->once()
            ->with($resume)
            ->andReturn("Skills\nPython");

        Http::fake([
            '*' => Http::response($this->report(), 200),
        ]);

        $result = (new ResumeAtsService($parser))
            ->generate($resume);

        Http::assertSent(
            fn ($request) => $request['resume_text'] === "Skills\nPython"
        );

        $this->assertSame($this->report(), $result);
    }

    public function test_invalid_strategy_is_rejected(): void
    {
        config(['ats.pdf_extractor' => 'unsupported']);

        Http::fake();

        $parser = Mockery::mock(ResumeParserService::class);

        $parser->shouldNotReceive('extractText');

        try {
            (new ResumeAtsService($parser))
                ->generate(new Resume);

            $this->fail('Invalid strategy was accepted.');
        } catch (RuntimeException $exception) {
            $this->assertSame(
                'Unsupported ATS PDF extraction strategy.',
                $exception->getMessage()
            );
        }

        Http::assertNothingSent();
    }

    public function test_poppler_strategy_sends_extracted_text(): void
    {
        config(['ats.pdf_extractor' => 'poppler']);

        $fixture = base_path(
            'tests/fixtures/resumes/enterprise-test-resume.pdf'
        );

        $this->assertFileExists($fixture);

        $relativePath = 'ats-strategy-'
            .bin2hex(random_bytes(12)).'.pdf';

        $path = storage_path('app/private/'.$relativePath);

        $this->assertTrue(copy($fixture, $path));

        try {
            $resume = new Resume([
                'file_path' => $relativePath,
            ]);

            $expected = app(
                PopplerResumeTextExtractor::class
            )->extractText($resume);

            $this->assertNotSame('', $expected);

            $parser = Mockery::mock(
                ResumeParserService::class
            );

            $parser->shouldNotReceive('extractText');

            Http::fake([
                '*' => Http::response($this->report(), 200),
            ]);

            $result = (new ResumeAtsService($parser))
                ->generate($resume);

            Http::assertSent(
                fn ($request) => $request['resume_text'] === $expected
            );

            $this->assertSame($this->report(), $result);
        } finally {
            if (is_file($path)) {
                unlink($path);
            }
        }
    }
}
