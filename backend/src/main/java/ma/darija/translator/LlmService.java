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
import java.net.http.HttpTimeoutException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.logging.Logger;

@ApplicationScoped
public class LlmService {

    private static final Logger LOG = Logger.getLogger(LlmService.class.getName());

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
            throw new WebApplicationException("LLM is not configured (GEMINI_API_KEY missing)", 500);
        }
        String model = System.getenv().getOrDefault("GEMINI_MODEL", "gemini-3.5-flash-lite");

        JsonObject body = Json.createObjectBuilder()
                .add("systemInstruction", Json.createObjectBuilder()
                        .add("parts", Json.createArrayBuilder()
                                .add(Json.createObjectBuilder().add("text", SYSTEM_PROMPT))))
                .add("contents", Json.createArrayBuilder()
                        .add(Json.createObjectBuilder()
                                .add("parts", Json.createArrayBuilder()
                                        .add(Json.createObjectBuilder().add("text", text)))))
                .add("generationConfig", Json.createObjectBuilder().add("temperature", 0.2))
                .build();

        HttpRequest request = HttpRequest.newBuilder(URI.create(BASE_URL + model + ":generateContent"))
                .header("Content-Type", "application/json; charset=utf-8")
                .header("x-goog-api-key", apiKey)
                .timeout(Duration.ofSeconds(30))
                .POST(HttpRequest.BodyPublishers.ofString(body.toString(), StandardCharsets.UTF_8))
                .build();

        HttpResponse<String> response;
        try {
            response = client.send(request, HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new WebApplicationException("LLM request interrupted", 502);
        } catch (HttpTimeoutException e) {
            LOG.warning("Gemini timeout: " + e);
            throw new WebApplicationException("LLM request timed out", 504);
        } catch (IOException e) {
            LOG.warning("Gemini I/O error: " + e);
            throw new WebApplicationException("LLM service unreachable", 502);
        }

        if (response.statusCode() != 200) {
            String b = response.body();
            LOG.warning("Gemini HTTP " + response.statusCode() + ": "
                    + (b.length() > 500 ? b.substring(0, 500) : b));
            throw toApiError(response.statusCode());
        }
        return extractText(response.body());
    }

    private WebApplicationException toApiError(int code) {
        return switch (code) {
            case 429 -> new WebApplicationException("LLM quota exceeded, please retry later", 429);
            case 400, 401, 403, 404 -> new WebApplicationException(
                    "LLM request rejected (check API key and model configuration)", 502);
            default -> new WebApplicationException("LLM service unavailable (HTTP " + code + ")", 502);
        };
    }

    private String extractText(String json) {
        try (JsonReader reader = Json.createReader(new StringReader(json))) {
            JsonObject root = reader.readObject();
            JsonArray candidates = root.getJsonArray("candidates");

            if (candidates == null || candidates.isEmpty()) {
                if (root.containsKey("promptFeedback")
                        && root.getJsonObject("promptFeedback").containsKey("blockReason")) {
                    throw new WebApplicationException("Text was blocked by the LLM safety filters", 422);
                }
                throw new WebApplicationException("Empty response from LLM", 502);
            }

            JsonObject content = candidates.getJsonObject(0).getJsonObject("content");
            if (content == null || !content.containsKey("parts")) {
                throw new WebApplicationException("Text was blocked by the LLM safety filters", 422);
            }

            JsonArray parts = content.getJsonArray("parts");
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < parts.size(); i++) {
                sb.append(parts.getJsonObject(i).getString("text", ""));
            }
            String result = sb.toString().trim();
            if (result.isEmpty()) {
                throw new WebApplicationException("Empty response from LLM", 502);
            }
            return result;
        } catch (WebApplicationException e) {
            throw e;
        } catch (RuntimeException e) {
            LOG.warning("Unexpected Gemini response: " + e);
            throw new WebApplicationException("Unexpected LLM response format", 502);
        }
    }
}