
package ma.darija.translator;

import jakarta.inject.Inject;
import jakarta.json.Json;
import jakarta.json.JsonException;
import jakarta.json.JsonObject;
import jakarta.json.JsonReader;
import jakarta.json.JsonValue;
import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import ma.darija.translator.model.TranslationResponse;

import java.io.StringReader;

@Path("/translate")
@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
public class TranslationResource {

    @Inject
    LlmService llmService;
    private static final int MAX_TEXT_LENGTH = 5000;

    @POST
    public TranslationResponse translate(String body) {

        if (body == null || body.isBlank()) {
            throw new BadRequestException("Request body is required");
        }

        JsonObject json;

        try (JsonReader reader =
                     Json.createReader(new StringReader(body))) {
            json = reader.readObject();
        } catch (JsonException e) {
            throw new BadRequestException("Invalid JSON body");
        }

        if (!json.containsKey("text")
                || json.isNull("text")
                || json.get("text").getValueType()
                != JsonValue.ValueType.STRING) {
            throw new BadRequestException("Field 'text' is required");
        }

        String original = json.getString("text");

        if (original.isBlank()) {
            throw new BadRequestException("Field 'text' is required");
        }

        if (original.length() > MAX_TEXT_LENGTH) {
            throw new BadRequestException(
                    "Text too long (max " + MAX_TEXT_LENGTH + " characters)"
            );
        }

        String translation = llmService.translateToDarija(original);

        return new TranslationResponse(original, translation);
    }
}
