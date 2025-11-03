using System.Text.Json.Serialization;

namespace SdnAuthServer.Model.Enums
{
    [JsonConverter(typeof(JsonStringEnumConverter))]
    public enum ResourceType
    {
        Host,
        Subnet,
        VLAN,
        Application
    }
}
