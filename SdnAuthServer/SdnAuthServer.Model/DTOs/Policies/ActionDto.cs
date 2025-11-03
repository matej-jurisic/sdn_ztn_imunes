namespace SdnAuthServer.Model.DTOs.Policies
{
    public class ActionDto(string Name)
    {
        public string Action { get; set; } = Name;
    }

    public static class Actions
    {
        public static readonly ActionDto Allow = new("allow");

        public static readonly ActionDto Deny = new("deny");
    }
}
