using SdnAuthServer.Domain.Core.Result;
using SdnAuthServer.Model.DTOs.Resources;

namespace SdnAuthServer.Domain.Interfaces
{
    public interface IResourcesService
    {
        Task<Result<List<ResourceDto>>> GetResourceList();
        Task<Result> CreateResource(CreateResourceDto request);
    }
}
