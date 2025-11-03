using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model;
using SdnAuthServer.Model.DTOs.Devices;
using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Domain.Services
{
    public class DevicesService(AppDbContext context) : IDevicesService
    {
        public async Task<Result> AddDeviceToResource(AddDeviceToResourceDto request)
        {
            var alreadyInResource = await context.DeviceResources.AnyAsync(x => x.DeviceId == request.DeviceId && x.ResourceId == request.ResourceId);
            var device = await context.Devices.FindAsync(request.DeviceId);
            var resource = await context.Resources.FindAsync(request.ResourceId);

            if (alreadyInResource || device == null || resource == null)
            {
                return Result.Failure(ResultStatus.BadRequest);
            }

            DeviceResource deviceResource = new()
            {
                DeviceId = request.DeviceId,
                ResourceId = request.ResourceId,
            };

            await context.DeviceResources.AddAsync(deviceResource);
            await context.SaveChangesAsync();
            return Result.Success();
        }

        public async Task<Result> CreateDevice(CreateDeviceDto request)
        {
            Device device = request.ToDomain();
            await context.Devices.AddAsync(device);
            await context.SaveChangesAsync();
            return Result.Success();
        }

        public async Task<Result<List<DeviceDto>>> GetDeviceList()
        {
            var deviceList = await context.Devices
                .Include(x => x.User)
                .Include(x => x.DeviceResources)
                    .ThenInclude(x => x.Resource)
                .Select(x => x.ToDto()).ToListAsync();
            return Result.Success(deviceList);
        }

        public async Task<Result> UpdateDevice(UpdateDeviceDto request)
        {
            var device = await context.Devices.FindAsync(request.Id);
            if (device == null) return Result.Failure(ResultStatus.NotFound);

            device.IP = request.IP;
            device.UserId = request.UserId;

            await context.SaveChangesAsync();
            return Result.Success();
        }
    }
}
