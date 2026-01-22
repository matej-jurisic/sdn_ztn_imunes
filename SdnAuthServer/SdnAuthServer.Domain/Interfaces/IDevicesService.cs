using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Model.DTOs.Devices;

namespace SdnAuthServer.Domain.Interfaces
{
    public interface IDevicesService
    {
        Task<Result<List<DeviceDto>>> GetDeviceList();
        Task<Result> CreateDevice(CreateDeviceDto request);
        Task<Result> UpdateDevice(UpdateDeviceDto request);
        Task<Result> AddDeviceToResource(AddDeviceToResourceDto request);
        Task<Result> LoginDevice(LoginDeviceDto request);
        Task<Result> RegisterIp(RegisterIpDto request);
    }
}
