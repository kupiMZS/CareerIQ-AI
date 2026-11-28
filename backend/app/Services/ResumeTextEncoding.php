<?php

namespace App\Services;

final class ResumeTextEncoding
{
    public static function normalize(string $text): string
    {
        return trim(mb_scrub($text, 'UTF-8'));
    }
}
