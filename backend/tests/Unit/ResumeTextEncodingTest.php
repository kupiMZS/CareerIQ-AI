<?php

namespace Tests\Unit;

use App\Services\ResumeTextEncoding;
use PHPUnit\Framework\TestCase;

final class ResumeTextEncodingTest extends TestCase
{
    public function test_valid_utf8_is_preserved(): void
    {
        $text = "Résumé ✓\nSkills: PHP";

        $this->assertSame(
            $text,
            ResumeTextEncoding::normalize($text)
        );
    }

    public function test_invalid_utf8_becomes_json_safe(): void
    {
        $invalid = "Skills: PHP\xC3\x28";

        $this->assertFalse(
            preg_match('//u', $invalid) === 1
        );

        $normalized = ResumeTextEncoding::normalize($invalid);

        $this->assertSame(
            1,
            preg_match('//u', $normalized)
        );

        $this->assertNotSame($invalid, $normalized);

        $encoded = json_encode(
            ['resume_text' => $normalized],
            JSON_THROW_ON_ERROR
        );

        $this->assertIsString($encoded);
    }

    public function test_surrounding_whitespace_is_trimmed(): void
    {
        $this->assertSame(
            'Skills: PHP',
            ResumeTextEncoding::normalize(
                " \nSkills: PHP\t "
            )
        );
    }
}
