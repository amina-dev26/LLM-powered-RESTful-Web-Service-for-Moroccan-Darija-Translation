
package ma.darija.translator;

import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.POST;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import ma.darija.translator.model.TranslationRequest;
import ma.darija.translator.model.TranslationResponse;

@Path("/translate")
@Consumes(MediaType.APPLICATION_JSON)
@Produces(MediaType.APPLICATION_JSON)
public class TranslationResource {

    @POST
    public TranslationResponse translate(TranslationRequest request) {

        if (request == null ||
                request.getText() == null ||
                request.getText().isBlank()) {

            throw new BadRequestException("Field 'text' is required");
        }

        // TODO Phase 2 : appel au LLM
        return new TranslationResponse(
                request.getText(),
                "[stub] " + request.getText()
        );
    }
}
