using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace SdnAuthServer.Model.Entities
{
    public class Policy
    {
        [Key]
        public int Id { get; set; }

        public int FromUserId { get; set; }
        [ForeignKey(nameof(FromUserId))]
        public virtual User FromUser { get; set; } = null!;

        [ForeignKey(nameof(ToResourceId))]
        public int ToResourceId { get; set; }
        public virtual Resource ToResource { get; set; } = null!;

        public string Action { get; set; } = string.Empty;
        public int Priority { get; set; }
    }
}
