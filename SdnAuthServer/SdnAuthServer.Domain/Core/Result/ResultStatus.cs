using System.Text.Json.Serialization;

namespace SdnAuthServer.Domain.Core.Result
{
    [JsonConverter(typeof(JsonStringEnumConverter))]
    public enum ResultStatus
    {
        Ok,
        BadRequest,
        Unauthorized,
        Forbidden,
        NotFound,
        Conflict,
        Error
    }
}