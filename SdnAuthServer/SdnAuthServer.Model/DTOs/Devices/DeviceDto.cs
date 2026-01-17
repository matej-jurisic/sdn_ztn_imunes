using SdnAuthServer.Model.DTOs.Resources;
using SdnAuthServer.Model.DTOs.Users;
using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Model.DTOs.Devices
{
    public class DeviceDto
    {
        public int Id { get; set; }
        public string? IP { get; set; } = string.Empty;
        public string Mac { get; set; } = string.Empty;

        public UserDto? User { get; set; } = null;
        public List<ResourceDto> Resources { get; set; } = [];
    }

    public static partial class DtoMapping
    {
        public static DeviceDto ToDto(this Device device) => new()
        {
            Id = device.Id,
            IP = device.IP,
            Mac = device.Mac,
            User = device.User?.ToDto(),
            Resources = [.. device.DeviceResources.Select(x => x.Resource.ToDto())]
        };
    }
}
