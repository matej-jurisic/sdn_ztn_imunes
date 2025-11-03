using SdnAuthServer.Model.Entities;
using SdnAuthServer.Model.Enums;

namespace SdnAuthServer.Model.DTOs.Resources
{
    public class CreateResourceDto
    {
        public string Name { get; set; } = string.Empty;
        public ResourceType Type { get; set; }
        public string Address { get; set; } = string.Empty;
        public string Protocol { get; set; } = string.Empty;
        public string Port { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
    }

    public static partial class DtoMapping
    {
        public static Resource ToDomain(this CreateResourceDto request) => new()
        {
            Address = request.Address,
            Protocol = request.Protocol,
            Port = request.Port,
            Description = request.Description,
            Type = request.Type,
            Name = request.Name,
        };
    }
}
