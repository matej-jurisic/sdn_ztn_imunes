using SdnAuthServer.Model.Entities;
using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Policies
{
    public class CreatePolicyDto
    {
        [Required]
        public int FromUserId { get; set; }
        [Required]
        public int ToResourceId { get; set; }

        public string Action { get; set; } = string.Empty;
        public int Priority { get; set; }
    }

    public static partial class DtoMapping
    {
        public static Policy ToDomain(this CreatePolicyDto request) => new()
        {
            FromUserId = request.FromUserId,
            ToResourceId = request.ToResourceId,
            Action = request.Action,
            Priority = request.Priority,
        };
    }
}
