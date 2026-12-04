
import { API_BASE_URL } from "../config/api";

export interface TranslationResponse {
  original: string;
  translation: string;
}

function encodeBase64(value: string): string {
  const characters =
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

  const bytes = new TextEncoder().encode(value);
  let result = "";

  for (let i = 0; i < bytes.length; i += 3) {
    const a = bytes[i];
    const hasB = i + 1 < bytes.length;
    const hasC = i + 2 < bytes.length;
    const b = hasB ? bytes[i + 1] : 0;
    const c = hasC ? bytes[i + 2] : 0;

    result += characters[a >> 2];
    result += characters[((a & 3) << 4) | (b >> 4)];
    result += hasB
      ? characters[((b & 15) << 2) | (c >> 6)]
      : "=";
    result += hasC ? characters[c & 63] : "=";
  }

  return result;
}

export async function translateText(
  text: string,
  username: string,
  password: string
): Promise<TranslationResponse> {
  const response = await fetch(`${API_BASE_URL}/translate`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Basic ${encodeBase64(`${username}:${password}`)}`,
    },
    body: JSON.stringify({ text }),
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      data?.message || `Erreur du serveur (${response.status})`
    );
  }

  return data as TranslationResponse;
}
