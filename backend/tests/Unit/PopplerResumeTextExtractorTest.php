<?php

namespace Tests\Unit;

use App\Services\PopplerResumeTextExtractor;
use PHPUnit\Framework\TestCase;
use RuntimeException;
use Symfony\Component\Process\Exception\ProcessTimedOutException;

class PopplerResumeTextExtractorTest extends TestCase
{
    private array $temporaryFiles = [];

    protected function tearDown(): void
    {
        foreach ($this->temporaryFiles as $path) {
            if (is_file($path)) {
                unlink($path);
            }
        }

        parent::tearDown();
    }

    private function temporaryFile(string $content): string
    {
        $path = tempnam(sys_get_temp_dir(), 'ats-pdf-');

        $this->assertNotFalse($path);

        $this->temporaryFiles[] = $path;

        file_put_contents($path, $content);

        return $path;
    }

    private function syntheticPdf(): string
    {
        $stream = implode("\n", [
            'BT',
            '/F1 12 Tf',
            '50 750 Td',
            '(Alex Example) Tj',
            '0 -20 Td',
            '(alex@example.test) Tj',
            '0 -20 Td',
            '(Skills) Tj',
            '0 -20 Td',
            '(Python and SQL) Tj',
            '0 -20 Td',
            '(Education) Tj',
            '0 -20 Td',
            '(Computer Science) Tj',
            '0 -20 Td',
            '(Experience) Tj',
            '0 -20 Td',
            '(Reduced processing time by 25 percent.) Tj',
            'ET',
        ])."\n";

        $objects = [
            '<< /Type /Catalog /Pages 2 0 R >>',
            '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
            '<< /Type /Page /Parent 2 0 R '
                .'/MediaBox [0 0 612 792] '
                .'/Resources << /Font << /F1 4 0 R >> >> '
                .'/Contents 5 0 R >>',
            '<< /Type /Font /Subtype /Type1 '
                .'/BaseFont /Helvetica >>',
            '<< /Length '.strlen($stream)." >>\n"
                ."stream\n".$stream.'endstream',
        ];

        $pdf = "%PDF-1.4\n";

        $offsets = [0];

        foreach ($objects as $index => $object) {
            $offsets[] = strlen($pdf);

            $number = $index + 1;

            $pdf .= "$number 0 obj\n"
                .$object."\nendobj\n";
        }

        $xref = strlen($pdf);

        $pdf .= "xref\n0 6\n";
        $pdf .= "0000000000 65535 f \n";

        foreach (array_slice($offsets, 1) as $offset) {
            $pdf .= sprintf("%010d 00000 n \n", $offset);
        }

        $pdf .= "trailer\n";
        $pdf .= "<< /Size 6 /Root 1 0 R >>\n";
        $pdf .= "startxref\n$xref\n%%EOF\n";

        return $pdf;
    }

    private function requirePoppler(): void
    {
        if (! is_executable('/usr/bin/pdftotext')) {
            $this->markTestSkipped(
                'Poppler executable is unavailable.'
            );
        }
    }

    public function test_extracts_synthetic_resume(): void
    {
        $this->requirePoppler();

        $path = $this->temporaryFile(
            $this->syntheticPdf()
        );

        $text = (new PopplerResumeTextExtractor)
            ->extractFile($path);

        $this->assertTrue(
            mb_check_encoding($text, 'UTF-8')
        );

        $this->assertStringContainsString(
            'alex@example.test',
            $text
        );

        $this->assertStringContainsString(
            'Python and SQL',
            $text
        );

        $this->assertStringContainsString(
            'Computer Science',
            $text
        );

        $this->assertStringContainsString(
            'Reduced processing time by 25 percent.',
            $text
        );

        $this->assertSame(trim($text), $text);
    }

    public function test_missing_file_is_rejected(): void
    {
        $path = $this->temporaryFile('');

        unlink($path);

        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'Resume PDF is unavailable.'
        );

        (new PopplerResumeTextExtractor)
            ->extractFile($path);
    }

    public function test_invalid_pdf_is_rejected(): void
    {
        $this->requirePoppler();

        $path = $this->temporaryFile(
            'This is not a PDF.'
        );

        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'Poppler could not extract PDF text.'
        );

        (new PopplerResumeTextExtractor)
            ->extractFile($path);
    }

    public function test_extraction_is_deterministic(): void
    {
        $this->requirePoppler();

        $path = $this->temporaryFile(
            $this->syntheticPdf()
        );

        $extractor = new PopplerResumeTextExtractor;

        $this->assertSame(
            $extractor->extractFile($path),
            $extractor->extractFile($path)
        );
    }

    private function temporaryExecutable(string $body): string
    {
        $path = $this->temporaryFile(
            "#!/bin/sh\n".$body."\n"
        );

        $this->assertTrue(chmod($path, 0700));

        return $path;
    }

    public function test_output_limit_is_enforced(): void
    {
        $binary = $this->temporaryExecutable(
            'printf "123456789"'
        );

        $path = $this->temporaryFile('Synthetic input');

        $extractor = new PopplerResumeTextExtractor(
            binary: $binary,
            timeoutSeconds: 2.0,
            maxOutputBytes: 8,
        );

        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'PDF extraction output limit exceeded.'
        );

        $extractor->extractFile($path);
    }

    public function test_exact_output_limit_is_accepted(): void
    {
        $binary = $this->temporaryExecutable(
            'printf "12345678"'
        );

        $path = $this->temporaryFile('Synthetic input');

        $extractor = new PopplerResumeTextExtractor(
            binary: $binary,
            timeoutSeconds: 2.0,
            maxOutputBytes: 8,
        );

        $this->assertSame(
            '12345678',
            $extractor->extractFile($path)
        );
    }

    public function test_process_timeout_is_enforced(): void
    {
        $binary = $this->temporaryExecutable(
            'exec sleep 5'
        );

        $path = $this->temporaryFile('Synthetic input');

        $extractor = new PopplerResumeTextExtractor(
            binary: $binary,
            timeoutSeconds: 0.2,
        );

        $this->expectException(
            ProcessTimedOutException::class
        );

        $extractor->extractFile($path);
    }

    public function test_stderr_counts_toward_output_limit(): void
    {
        $binary = $this->temporaryExecutable(
            'printf "123456789" >&2'
        );

        $path = $this->temporaryFile('Synthetic input');

        $extractor = new PopplerResumeTextExtractor(
            binary: $binary,
            timeoutSeconds: 2.0,
            maxOutputBytes: 8,
        );

        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'PDF extraction output limit exceeded.'
        );

        $extractor->extractFile($path);
    }

    public function test_invalid_limits_are_rejected(): void
    {
        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'Invalid PDF extraction limits.'
        );

        new PopplerResumeTextExtractor(
            timeoutSeconds: 0.0,
        );
    }

    public function test_invalid_output_limit_is_rejected(): void
    {
        $this->expectException(RuntimeException::class);

        $this->expectExceptionMessage(
            'Invalid PDF extraction limits.'
        );

        new PopplerResumeTextExtractor(
            maxOutputBytes: 0,
        );
    }
}
