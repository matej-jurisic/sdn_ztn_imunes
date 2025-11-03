using SdnAuthServer.Model.DTOs.Devices;
using SdnAuthServer.Model.DTOs.Resources;
using SdnAuthServer.Model.DTOs.Users;
using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Model.DTOs.Policies
{
    public class PolicyDto
    {
        public int Id { get; set; }

        public UserDto FromUser { get; set; } = null!;
        public ResourceDto ToResource { get; set; } = null!;

        public string Action { get; set; } = string.Empty;
        public int Priority { get; set; }
    }

    public static partial class DtoMapping
    {
        public static PolicyDto ToDto(this Policy policy) => new()
        {
            Id = policy.Id,
            FromUser = policy.FromUser.ToDto(),
            ToResource = policy.ToResource.ToDto(),
            Action = policy.Action,
            Priority = policy.Priority,
        };
    }
}
