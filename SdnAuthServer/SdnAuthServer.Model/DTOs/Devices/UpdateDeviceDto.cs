using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Devices
{
    public class UpdateDeviceDto
    {
        [Required]
        public int Id { get; set; }
        [Required]
        public string IP { get; set; } = string.Empty;
        public int? UserId { get; set; }
    }
}
