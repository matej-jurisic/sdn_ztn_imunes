using SdnAuthServer.Model.Enums;
using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.Entities
{
    public class Resource
    {
        [Key]
        public int Id { get; set; }
        public string Name { get; set; } = string.Empty;
        public ResourceType Type { get; set; }
        public string Address { get; set; } = string.Empty;
        public string Protocol { get; set; } = string.Empty;
        public string Port { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;

        public virtual List<DeviceResource> DeviceResources { get; set; } = [];
    }
}
