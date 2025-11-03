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
        [ProducesResponseType(typeof(Result), StatusCodes.Status200OK)]
        public async Task<IActionResult> CreateUser([FromBody] CreateUserDto request)
        {
            return GetApiResult(await usersService.CreateUser(request));
        }

        [HttpGet]
        [ProducesResponseType(typeof(Result<List<UserDto>>), StatusCodes.Status200OK)]
        public async Task<IActionResult> GetUserList()
        {
            return GetApiResult(await usersService.GetUserList());
        }
    }
}
