using SdnAuthServer.Model.Entities;
using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Users
{
    public class CreateUserDto
    {
        [Required]
        public string Name { get; set; } = string.Empty;
        [Required]
        public string Role { get; set; } = string.Empty;
    }

    public static partial class DtoMapping
    {
        public static User ToDomain(this CreateUserDto request) => new()
        {
            Name = request.Name,
            Role = request.Role,
        };
    }
}
