using SdnAuthServer.Model.Entities;
using SdnAuthServer.Model.Enums;

namespace SdnAuthServer.Model.DTOs.Resources
{
    public class ResourceDto
    {
        public int Id { get; set; }
        public string Name { get; set; } = string.Empty;
        public ResourceType Type { get; set; }
        public string Address { get; set; } = string.Empty;
        public string Protocol { get; set; } = string.Empty;
        public string Port { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
    }

    public static partial class DtoMapping
    {
        public static ResourceDto ToDto(this Resource resource) => new()
        {
            Address = resource.Address,
            Protocol = resource.Protocol,
            Port = resource.Port,
            Description = resource.Description,
            Id = resource.Id,
            Name = resource.Name,
            Type = resource.Type,
        };
    }
}
