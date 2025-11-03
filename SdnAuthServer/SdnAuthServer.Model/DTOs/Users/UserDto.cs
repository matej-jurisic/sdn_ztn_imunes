using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Model.DTOs.Users
{
    public class UserDto
    {
        public int Id { get; set; }
        public string Name { get; set; } = string.Empty;
        public string Role { get; set; } = string.Empty;
    }

    public static partial class DtoMapping
    {
        public static UserDto ToDto(this User user) => new()
        {
            Id = user.Id,
            Name = user.Name,
            Role = user.Role,
        };
    }
}
