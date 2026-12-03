package ma.darija.translator;

import jakarta.enterprise.context.ApplicationScoped;
import jakarta.json.Json;
import jakarta.json.JsonArray;
import jakarta.json.JsonObject;
import jakarta.json.JsonReader;
import jakarta.ws.rs.WebApplicationException;

import java.io.IOException;
import java.io.StringReader;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

@ApplicationScoped
public class LlmService {

    private static final String SYSTEM_PROMPT =
            "You are a professional translator. Translate the user's text into Moroccan Darija "
                    + "(the Arabic dialect of Morocco) written in Arabic script. Keep the meaning and tone. "
                    + "Return only the translation, with no explanation, no quotes and no transliteration.";

    private static final String BASE_URL =
            "https://generativelanguage.googleapis.com/v1beta/models/";

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    public String translateToDarija(String text) {
        String apiKey = System.getenv("GEMINI_API_KEY");

        if (apiKey == null || apiKey.isBlank()) {
            throw new WebApplicationException(
                    "LLM is not configured (GEMINI_API_KEY missing)", 500);
        }

        String model = System.getenv().getOrDefault(
                "GEMINI_MODEL", "gemini-3.5-flash-lite");

        JsonObject body = Json.createObjectBuilder()
                .add("systemInstruction", Json.createObjectBuilder()
                        .add("parts", Json.createArrayBuilder()
                                .add(Json.createObjectBuilder()
                                        .add("text", SYSTEM_PROMPT))))
                .add("contents", Json.createArrayBuilder()
                        .add(Json.createObjectBuilder()
                                .add("parts", Json.createArrayBuilder()
                                        .add(Json.createObjectBuilder()
                                                .add("text", text)))))
                .add("generationConfig",
                        Json.createObjectBuilder().add("temperature", 0.2))
                .build();

        HttpRequest request = HttpRequest.newBuilder(
                        URI.create(BASE_URL + model + ":generateContent"))
                .header("Content-Type", "application/json; charset=utf-8")
                .header("x-goog-api-key", apiKey)
                .timeout(Duration.ofSeconds(30))
                .POST(HttpRequest.BodyPublishers.ofString(
                        body.toString(), StandardCharsets.UTF_8))
                .build();

        HttpResponse<String> response;

        try {
            response = client.send(
                    request,
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new WebApplicationException("LLM request interrupted", 502);
        } catch (IOException e) {
            throw new WebApplicationException("LLM request failed", 502);
        }

        if (response.statusCode() != 200) {
            throw new WebApplicationException(
                    "LLM error: HTTP " + response.statusCode(), 502);
        }

        return extractText(response.body());
    }

    private String extractText(String json) {
        try (JsonReader reader =
                     Json.createReader(new StringReader(json))) {

            JsonArray candidates =
                    reader.readObject().getJsonArray("candidates");

            if (candidates == null || candidates.isEmpty()) {
                throw new WebApplicationException(
                        "Empty response from LLM", 502);
            }

            JsonArray parts = candidates.getJsonObject(0)
                    .getJsonObject("content")
                    .getJsonArray("parts");

            StringBuilder sb = new StringBuilder();

            for (int i = 0; i < parts.size(); i++) {
                sb.append(parts.getJsonObject(i).getString("text", ""));
            }

            String result = sb.toString().trim();

            if (result.isEmpty()) {
                throw new WebApplicationException(
                        "Empty response from LLM", 502);
            }

            return result;

        } catch (WebApplicationException e) {
            throw e;
        } catch (RuntimeException e) {
            throw new WebApplicationException(
                    "Unexpected LLM response format", 502);
        }
    }
}
