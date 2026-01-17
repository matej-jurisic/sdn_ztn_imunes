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
        public async Task<IActionResult> CreatePolicy([FromBody] CreatePolicyDto request)
        {
            return GetApiResult(await policiesService.CreatePolicy(request));
        }

        [HttpGet]
        public async Task<IActionResult> GetPolicyList()
        {
            return GetApiResult(await policiesService.GetPolicyList());
        }

        [HttpGet("check")]
        public async Task<IActionResult> CheckPolicy([FromQuery] string fromMac, [FromQuery] string toMac)
        {
            return GetApiResult(await policiesService.CheckPolicy(fromMac, toMac));
        }

        [HttpPut("{id}")]
        public async Task<IActionResult> UpdatePolicy([FromRoute]int id, [FromBody] UpdatePolicyDto request)
        {
            return GetApiResult(await policiesService.UpdatePolicy(id, request));
        }
    }
}
