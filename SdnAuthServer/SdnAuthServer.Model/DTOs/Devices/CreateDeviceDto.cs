using SdnAuthServer.Model.Entities;
using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Devices
{
    public class CreateDeviceDto
    {
        [Required] public string Mac { get; set; } = string.Empty;
        public string Ip { get; set; } = string.Empty;
        public int? UserId { get; set; }
    }

    public static partial class DtoMapping
    {
        public static Device ToDomain(this CreateDeviceDto request) => new()
        {
            Mac = request.Mac,
            Ip = request.Ip,
            UserId = request.UserId
        };
    }
}
