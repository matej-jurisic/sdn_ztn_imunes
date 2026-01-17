using Microsoft.AspNetCore.Mvc;
using SdnAuthServer.API.Core;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model.DTOs.Users;

namespace SdnAuthServer.API.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class UsersController(IUsersService usersService) : BaseController
    {
        [HttpPost]
        public async Task<IActionResult> CreateUser([FromBody] CreateUserDto request)
        {
            return GetApiResult(await usersService.CreateUser(request));
        }

        [HttpGet]
        public async Task<IActionResult> GetUserList()
        {
            return GetApiResult(await usersService.GetUserList());
        }
    }
}
