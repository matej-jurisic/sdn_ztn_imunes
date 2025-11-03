using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace SdnAuthServer.Model.Entities
{
    public class DeviceResource
    {
        [Key]
        public int Id { get; set; }
        public int ResourceId { get; set; }
        [ForeignKey(nameof(ResourceId))]
        public virtual Resource Resource { get; set; } = null!;

        public int DeviceId { get; set; }
        [ForeignKey(nameof(DeviceId))]
        public virtual Device Device { get; set; } = null!;
    }
}
