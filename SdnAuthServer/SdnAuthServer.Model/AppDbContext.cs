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
        
        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            base.OnModelCreating(modelBuilder);

            // 1. Seed Users
            modelBuilder.Entity<User>().HasData(
                new User { Id = 1, Name = "DHCP Server", Role = "Server" },
                new User { Id = 2, Name = "Hostapd AP", Role = "Access point" },
                new User { Id = 3, Name = "SDN Controller", Role = "Controller" },
                new User { Id = 4, Name = "testuser", Role = "User" },
                new User { Id = 5, Name = "newuser", Role = "User" }
            );

            // 2. Seed Resources
            modelBuilder.Entity<Resource>().HasData(
                new Resource { Id = 1, Name = "Policy API", Address = "10.0.0.28", Port = "8080", Protocol = "HTTP" },
                new Resource { Id = 2, Name = "Lab Server", Address = "10.0.0.27", Port = "5432", Protocol = "TCP" },
                new Resource { Id = 3, Name = "Db Server", Address = "10.0.0.26", Port = "5432", Protocol = "TCP" }
            );

            // 3. Seed Devices (Note: Use the foreign key ID, not the navigation property)
            modelBuilder.Entity<Device>().HasData(
                new Device { Id = 1, UserId = 1, Ip = "10.0.5.5", Mac = "42:00:aa:00:00:18" },
                new Device { Id = 2, UserId = 2, Ip = "10.0.0.1", Mac = "42:00:aa:00:00:07" },
                new Device { Id = 3, UserId = null, Ip = "10.0.0.28", Mac = "42:00:aa:00:00:0a" },
                new Device { Id = 4, UserId = null, Ip = "10.0.0.27", Mac = "42:00:aa:00:00:14" },
                new Device { Id = 5, UserId = null, Ip = "10.0.0.26", Mac = "42:00:aa:00:00:12" },
                new Device { Id = 6, UserId = null, Ip = "10.0.4.10", Mac = "42:00:aa:00:00:16" }
            );

            // 4. Seed Junction Table (DeviceResource)
            modelBuilder.Entity<DeviceResource>().HasData(
                new DeviceResource { Id = 1, DeviceId = 3, ResourceId = 1 },
                new DeviceResource { Id = 2, DeviceId = 4, ResourceId = 2 },
                new DeviceResource { Id = 3, DeviceId = 5, ResourceId = 3 }
            );

            // 5. Seed Policies
            modelBuilder.Entity<Policy>().HasData(
                new Policy { Id = 1, FromUserId = 1, ToResourceId = 1, Action = "allow", Priority = 1 },
                new Policy { Id = 2, FromUserId = 2, ToResourceId = 1, Action = "allow", Priority = 1 },
                new Policy { Id = 3, FromUserId = 3, ToResourceId = 1, Action = "allow", Priority = 1 },
                new Policy { Id = 4, FromUserId = 4, ToResourceId = 2, Action = "allow", Priority = 1 },
                new Policy { Id = 5, FromUserId = 5, ToResourceId = 3, Action = "allow", Priority = 1 }
            );
        }
    }
}
