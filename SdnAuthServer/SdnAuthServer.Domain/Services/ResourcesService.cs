using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model;
using SdnAuthServer.Model.DTOs.Resources;

namespace SdnAuthServer.Domain.Services
{
    public class ResourcesService(AppDbContext context) : IResourcesService
    {
        public async Task<Result> CreateResource(CreateResourceDto request)
        {
            var resource = request.ToDomain();
            await context.Resources.AddAsync(resource);
            await context.SaveChangesAsync();
            return Result.Success();
        }

        public async Task<Result<List<ResourceDto>>> GetResourceList()
        {
            var resources = await context.Resources.Select(x => x.ToDto()).ToListAsync();
            return Result.Success(resources);
        }
    }
}
