using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Model.DTOs.Users;

namespace SdnAuthServer.Domain.Interfaces
{
    public interface IUsersService
    {
        public Task<Result<UserDto>> GetUser(int id);
        public Task<Result<List<UserDto>>> GetUserList();
        public Task<Result> CreateUser(CreateUserDto request);
    }
}
