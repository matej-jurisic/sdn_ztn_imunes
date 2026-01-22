namespace SdnAuthServer.Model.DTOs.Devices
{
    public class RegisterIpDto
    {
        public string Mac { get; set; } = null!;
        public string Ip { get; set; } = null!;
    }
}