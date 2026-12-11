<?php

namespace App\Services;

use App\Models\Resume;
use RuntimeException;
use Symfony\Component\Process\Process;

final class PopplerResumeTextExtractor
{
    public function __construct(
        private string $binary = '/usr/bin/pdftotext',
        private float $timeoutSeconds = 15.0,
        private int $maxOutputBytes = 2 * 1024 * 1024,
    ) {
        if (
            $this->timeoutSeconds <= 0
            || $this->maxOutputBytes <= 0
        ) {
            throw new RuntimeException(
                'Invalid PDF extraction limits.'
            );
        }
    }

    public function extractText(Resume $resume): string
    {
        return $this->extractFile(
            storage_path('app/private/'.$resume->file_path)
        );
    }

    public function extractFile(string $filePath): string
    {
        $resolvedPath = realpath($filePath);

        if (
            $resolvedPath === false
            || ! is_file($resolvedPath)
            || ! is_readable($resolvedPath)
        ) {
            throw new RuntimeException(
                'Resume PDF is unavailable.'
            );
        }

        $process = new Process([
            $this->binary,
            '-enc',
            'UTF-8',
            '-nopgbrk',
            $resolvedPath,
            '-',
        ]);

        $process->setTimeout($this->timeoutSeconds);

        $outputBytes = 0;

        try {
            $process->run(
                function (
                    string $type,
                    string $buffer
                ) use (&$outputBytes): void {
                    $outputBytes += strlen($buffer);

                    if ($outputBytes > $this->maxOutputBytes) {
                        throw new RuntimeException(
                            'PDF extraction output limit exceeded.'
                        );
                    }
                }
            );

            if (! $process->isSuccessful()) {
                throw new RuntimeException(
                    'Poppler could not extract PDF text.'
                );
            }

            return ResumeTextEncoding::normalize(
                $process->getOutput()
            );
        } finally {
            if ($process->isRunning()) {
                $process->stop(0);
            }
        }
    }
}
