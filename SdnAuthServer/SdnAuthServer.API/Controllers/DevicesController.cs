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
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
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
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
        public async Task<IActionResult> UpdateDevice([FromBody] UpdateDeviceDto request)
        {
            return GetApiResult(await devicesService.UpdateDevice(request));
        }

        [HttpPost("resource")]
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
        public async Task<IActionResult> AddDeviceToResource([FromBody] AddDeviceToResourceDto request)
        {
            return GetApiResult(await devicesService.AddDeviceToResource(request));
        }
    }
}
