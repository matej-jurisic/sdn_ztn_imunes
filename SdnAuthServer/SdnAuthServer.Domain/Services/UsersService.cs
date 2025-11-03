using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model;
using SdnAuthServer.Model.DTOs.Users;
using SdnAuthServer.Model.Entities;

namespace SdnAuthServer.Domain.Services
{
    public class UsersService(AppDbContext context) : IUsersService
    {
        public async Task<Result> CreateUser(CreateUserDto request)
        {
            User user = request.ToDomain();
            await context.Users.AddAsync(user);
            await context.SaveChangesAsync();
            return Result.Success();
        }

        public async Task<Result<UserDto>> GetUser(int id)
        {
            var foundUser = await context.Users.FindAsync(id);
            if (foundUser == null)
            {
                return Result.Failure(ResultStatus.NotFound);
            }
            return Result.Success(foundUser.ToDto());
        }

        public async Task<Result<List<UserDto>>> GetUserList()
        {
            var userList = await context.Users.Select(x => x.ToDto()).ToListAsync();
            return Result.Success(userList);
        }
    }
}
