using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Model
{
    public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
    {
        public DbSet<Device> Devices { get; set; }
        public DbSet<User> Users { get; set; }
        public DbSet<Policy> Policies { get; set; }
        public DbSet<Resource> Resources { get; set; }
        public DbSet<DeviceResource> DeviceResources { get; set; }
    }
}
