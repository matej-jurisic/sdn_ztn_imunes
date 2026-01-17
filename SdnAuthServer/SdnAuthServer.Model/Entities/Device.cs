using System.ComponentModel.DataAnnotations.Schema;

namespace SdnAuthServer.Model.Entities
{
    public class Device
    {
        public int Id { get; set; }

        public int? UserId { get; set; }
        [ForeignKey(nameof(UserId))]
        public virtual User? User { get; set; }

        public string? IP { get; set; } = string.Empty;
        public string Mac { get; set; } = string.Empty;

        public virtual List<DeviceResource> DeviceResources { get; set; } = [];
    }
}
