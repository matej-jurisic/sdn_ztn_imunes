using Microsoft.AspNetCore.Mvc;
using SdnAuthServer.API.Core;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model.DTOs.Policies;

namespace SdnAuthServer.API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class PoliciesController(IPoliciesService policiesService) : BaseController
    {
        [HttpPost]
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
        public async Task<IActionResult> CreatePolicy([FromBody] CreatePolicyDto request)
        {
            return GetApiResult(await policiesService.CreatePolicy(request));
        }

        [HttpGet]
        [ProducesResponseType(typeof(Result<List<PolicyDto>>), StatusCodes.Status200OK)]
        public async Task<IActionResult> GetPolicyList()
        {
            return GetApiResult(await policiesService.GetPolicyList());
        }

        [HttpGet("check")]
        [ProducesResponseType(typeof(Result<ActionDto>), StatusCodes.Status200OK)]
        public async Task<IActionResult> CheckPolicy([FromQuery] string fromIP, [FromQuery] string toIP)
        {
            return GetApiResult(await policiesService.CheckPolicy(fromIP, toIP));
        }
    }
}
