using Microsoft.AspNetCore.Mvc;
using SdnAuthServer.Domain.Core.Result;

namespace SdnAuthServer.API.Core
{
    public class BaseController : ControllerBase
    {
        [NonAction]
        public ObjectResult GetApiResult(ResultBase result) => result.StatusCode switch
        {
            ResultStatus.Ok => Ok(result),
            ResultStatus.BadRequest => BadRequest(result),
            ResultStatus.Unauthorized => Unauthorized(result),
            ResultStatus.Forbidden => StatusCode(StatusCodes.Status403Forbidden, result),
            ResultStatus.NotFound => NotFound(result),
            ResultStatus.Conflict => Conflict(result),
            ResultStatus.Error => StatusCode(500, result),
            _ => StatusCode(500, new Result
            {
                Messages = ["An unexpected error occurred"],
                StatusCode = ResultStatus.Error
            })
        };
    }
}