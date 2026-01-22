using Microsoft.AspNetCore.Mvc;
using SdnAuthServer.API.Core;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model.DTOs.Devices;

namespace SdnAuthServer.API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class DevicesController(IDevicesService devicesService) : BaseController
    {
        [HttpPost]
        public async Task<IActionResult> CreateDevice([FromBody] CreateDeviceDto request)
        {
            return GetApiResult(await devicesService.CreateDevice(request));
        }

        [HttpGet]
        [ProducesResponseType(typeof(Result<List<DeviceDto>>), StatusCodes.Status200OK)]
        public async Task<IActionResult> GetDeviceList()
        {
            return GetApiResult(await devicesService.GetDeviceList());
        }

        [HttpPut]
        public async Task<IActionResult> UpdateDevice([FromBody] UpdateDeviceDto request)
        {
            return GetApiResult(await devicesService.UpdateDevice(request));
        }

        [HttpPost("resource")]
        public async Task<IActionResult> AddDeviceToResource([FromBody] AddDeviceToResourceDto request)
        {
            return GetApiResult(await devicesService.AddDeviceToResource(request));
        }

        [HttpPost("login")]
        public async Task<IActionResult> LoginDevice([FromBody] LoginDeviceDto request)
        {
            return GetApiResult(await devicesService.LoginDevice(request));
        }
        
        [HttpPost("register-ip")]
        public async Task<IActionResult> RegisterIp([FromBody] RegisterIpDto request)
        {
            return GetApiResult(await devicesService.RegisterIp(request));
        }
    }
}
