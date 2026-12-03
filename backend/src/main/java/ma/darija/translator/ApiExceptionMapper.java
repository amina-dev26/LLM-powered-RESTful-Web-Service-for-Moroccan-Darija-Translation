
package ma.darija.translator;

import jakarta.json.bind.JsonbException;
import jakarta.ws.rs.WebApplicationException;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import jakarta.ws.rs.ext.ExceptionMapper;
import jakarta.ws.rs.ext.Provider;
import ma.darija.translator.model.ErrorResponse;

@Provider
public class ApiExceptionMapper implements ExceptionMapper<Exception> {

    @Override
    public Response toResponse(Exception e) {
        int status;
        String message;

        if (isJsonError(e)) {
            status = 400;
            message = "Invalid JSON body";
        } else if (e instanceof WebApplicationException wae) {
            status = wae.getResponse().getStatus();
            message = e.getMessage();
        } else {
            status = 500;
            message = "Internal server error";
        }

        return Response.status(status)
                .type(MediaType.APPLICATION_JSON)
                .entity(new ErrorResponse(status, message))
                .build();
    }

    private boolean isJsonError(Throwable t) {
        while (t != null) {
            if (t instanceof JsonbException) {
                return true;
            }
            t = t.getCause();
        }
        return false;
    }
}
