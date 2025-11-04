using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.DTOs.Policies
{
    public class UpdatePolicyDto
    {
        public string Action { get; set; } = string.Empty;
        public int Priority { get; set; }
    }
}
