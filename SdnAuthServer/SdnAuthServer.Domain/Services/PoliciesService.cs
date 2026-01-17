using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model;
using SdnAuthServer.Model.DTOs.Policies;

namespace SdnAuthServer.Domain.Services
{
    public class PoliciesService(AppDbContext context) : IPoliciesService
    {
        public async Task<Result> CreatePolicy(CreatePolicyDto request)
        {
            var policy = request.ToDomain();
            await context.Policies.AddAsync(policy);
            await context.SaveChangesAsync();
            return Result.Success();
        }

        public async Task<Result<ActionDto>> CheckPolicy(string fromMac, string toMac)
        {
            var deviceFrom = await context.Devices
                .Include(x => x.User)
                .FirstOrDefaultAsync(x => x.Mac == fromMac);
            var deviceTo = await context.Devices
                .Include(x => x.DeviceResources)
                .FirstOrDefaultAsync(x => x.Mac == toMac);

            if (deviceFrom?.UserId == null || deviceTo == null) return Result.Success(Actions.Deny);

            var resources = deviceTo.DeviceResources.Select(x => x.ResourceId).ToList();

            var policy = await context.Policies.FirstOrDefaultAsync(x => x.FromUserId == deviceFrom.UserId && resources.Contains(x.ToResourceId));

            if (policy == null) return Result.Success(Actions.Deny);

            return Result.Success(new ActionDto(policy.Action));
        }

        public async Task<Result> UpdatePolicy(int id, UpdatePolicyDto request)
        {
            var policy = await context.Policies.FindAsync(id);
            if (policy == null) return Result.Failure(ResultStatus.NotFound);
            
            policy.Action = request.Action;
            policy.Priority = request.Priority;
            
            await context.SaveChangesAsync();   
            return Result.Success();
        }

        public async Task<Result<List<PolicyDto>>> GetPolicyList()
        {
            var policyList = await context.Policies
                .Include(x => x.ToResource)
                .Include(x => x.FromUser)
                .Select(x => x.ToDto()).ToListAsync();

            return Result.Success(policyList);
        }
    }
}
