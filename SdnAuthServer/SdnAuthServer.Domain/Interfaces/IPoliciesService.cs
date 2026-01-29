using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Model.DTOs.Policies;

namespace SdnAuthServer.Domain.Interfaces
{
    public interface IPoliciesService
    {
        Task<Result<List<PolicyDto>>> GetPolicyList();
        Task<Result> CreatePolicy(CreatePolicyDto request);
        Task<Result<UpdatePolicyDto>> CheckPolicy(string fromIp, string toIp);
        Task<Result> UpdatePolicy(int id, UpdatePolicyDto request);
    }
}
