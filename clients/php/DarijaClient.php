<?php
declare(strict_types=1);

class DarijaClient
{
    public function __construct(
        private string $baseUrl,
        private string $user,
        private string $password,
        private int $timeout = 60
    ) {
    }

    public static function fromEnv(): self
    {
        return new self(
            getenv('DARIJA_API_URL') ?: 'http://localhost:8080/darija-translator/api',
            getenv('DARIJA_USER') ?: 'darija',
            getenv('DARIJA_PASSWORD') ?: ''
        );
    }

    public function translate(string $text): string
    {
        if ($this->password === '') {
            throw new RuntimeException('DARIJA_PASSWORD is not set');
        }

        $ch = curl_init($this->baseUrl . '/translate');
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => json_encode(['text' => $text], JSON_UNESCAPED_UNICODE),
            CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Accept: application/json'],
            CURLOPT_HTTPAUTH => CURLAUTH_BASIC,
            CURLOPT_USERPWD => $this->user . ':' . $this->password,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
        ]);

        $body = curl_exec($ch);
        if ($body === false) {
            throw new RuntimeException('Server unreachable: ' . curl_error($ch));
        }
        $status = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
        $data = json_decode($body, true);
        curl_close($ch);

        if ($status === 200 && isset($data['translation'])) {
            return $data['translation'];
        }

        $message = is_array($data) && isset($data['message'])
            ? $data['message']
            : 'Request failed';

        throw new RuntimeException("HTTP $status: $message");
    }
}
