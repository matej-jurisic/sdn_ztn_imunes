using System.ComponentModel.DataAnnotations;

namespace SdnAuthServer.Model.Entities
{
    public class User
    {
        [Key]
        public int Id { get; set; }
        public string Name { get; set; } = string.Empty;
        public string Role { get; set; } = string.Empty;
    }
}
