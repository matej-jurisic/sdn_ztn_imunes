using Microsoft.AspNetCore.Mvc;
using SdnAuthServer.API.Core;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model.DTOs.Resources;

namespace SdnAuthServer.API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class ResourcesController(IResourcesService resourcesService) : BaseController
    {
        [HttpGet]
        [ProducesResponseType(typeof(ResourceDto), StatusCodes.Status200OK)]
        public async Task<IActionResult> GetResourceList()
        {
            return GetApiResult(await resourcesService.GetResourceList());
        }

        [HttpPost]
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
        public async Task<IActionResult> CreateResource(CreateResourceDto request)
        {
            return GetApiResult(await resourcesService.CreateResource(request));
        }
    }
}
