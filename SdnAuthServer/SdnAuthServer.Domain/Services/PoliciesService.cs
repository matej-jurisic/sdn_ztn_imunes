using Microsoft.EntityFrameworkCore;
using SdnAuthServer.Model.Entities;
using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Domain.Interfaces;
using SdnAuthServer.Model;
using SdnAuthServer.Model.DTOs.Policies;
using System.Net.Http;
using Microsoft.Extensions.Http;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;


namespace SdnAuthServer.Domain.Services
{
    public class PoliciesService(AppDbContext context, IHttpClientFactory httpClientFactory) : IPoliciesService
    {

        private readonly HttpClient _httpClient = httpClientFactory.CreateClient();

        public async Task<Result> CreatePolicy(CreatePolicyDto request)
        {
            var policy = request.ToDomain();

            await context.Policies.AddAsync(policy);
            await context.SaveChangesAsync();

            await SendPolicyToRyu(policy);

            return Result.Success();
        }

        public async Task<Result<UpdatePolicyDto>> CheckPolicy(string fromIp, string toIp)
        {
            var deviceFrom = await context.Devices
                .Include(x => x.User)
                .FirstOrDefaultAsync(x => x.Ip == fromIp);
            var deviceTo = await context.Devices
                .Include(x => x.DeviceResources)
                .FirstOrDefaultAsync(x => x.Ip == toIp);

            if (deviceFrom?.UserId == null || deviceTo == null) return Result.Success(new UpdatePolicyDto { Action = "deny", Priority = 20 });

            var resources = deviceTo.DeviceResources.Select(x => x.ResourceId).ToList();

            var policy = await context.Policies
                .Where(x => x.FromUserId == deviceFrom.UserId && resources.Contains(x.ToResourceId))
                .OrderBy(x => x.Priority)
                .FirstOrDefaultAsync();

            if (policy == null) return Result.Success(new UpdatePolicyDto { Action = "deny", Priority = 20 });

            return Result.Success(new UpdatePolicyDto
            {
                Action = policy.Action,
                Priority = policy.Priority
            });
        }

        public async Task<Result> UpdatePolicy(int id, UpdatePolicyDto request)
        {
            var policy = await context.Policies.FindAsync(id);
            if (policy == null) return Result.Failure(ResultStatus.NotFound);
            
            policy.Action = request.Action;
            policy.Priority = request.Priority;
            
            await context.SaveChangesAsync();   

            await SendPolicyToRyu(policy);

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

        private async Task SendPolicyToRyu(Policy policy)
        {
            // Get all devices of user
            var devicesFrom = await context.Devices
                .Where(d => d.UserId == policy.FromUserId)
                .ToListAsync();

            // Get all devices linked to the resource
            var devicesTo = await context.Devices
                .Include(d => d.DeviceResources)
                .Where(d => d.DeviceResources.Any(r => r.ResourceId == policy.ToResourceId))
                .ToListAsync();

            if (!devicesFrom.Any() || !devicesTo.Any()) return;

            // Build list of all MAC combinations
            var ipPairs = new List<object>();
             foreach (var from in devicesFrom)
            {
                foreach (var to in devicesTo)
                {
                   ipPairs.Add(new
                    {
                        src_ip = from.Ip,
                        dst_ip = to.Ip
                    });
                }
            }

            var payload = new
            {
                pairs = ipPairs,
                priority = policy.Priority,
                action = policy.Action.ToLower()
            };

            string jsonString = JsonSerializer.Serialize(payload);
            var content = new StringContent(jsonString, Encoding.UTF8, "application/json");

            try
            {
                await _httpClient.PostAsync("http://10.0.10.20:8080/policy_update", content);
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Failed to send policy to Ryu: {ex.Message}");
            }
        }
    }
}
