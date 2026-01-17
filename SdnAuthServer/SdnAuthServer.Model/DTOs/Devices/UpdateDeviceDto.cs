using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Devices
{
    public class UpdateDeviceDto
    {
        [Required]
        public int Id { get; set; }
        [Required]
        public string? IP { get; set; }
        public string Mac { get; set; } = string.Empty;
    }
}
