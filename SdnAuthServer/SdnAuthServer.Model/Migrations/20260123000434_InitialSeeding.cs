using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

#pragma warning disable CA1814 // Prefer jagged arrays over multidimensional

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class InitialSeeding : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.InsertData(
                table: "Devices",
                columns: new[] { "Id", "Ip", "Mac", "UserId" },
                values: new object[,]
                {
                    { 3, "10.0.0.28", "42:00:aa:00:00:1d", null },
                    { 4, "10.0.0.27", "42:00:aa:00:00:14", null },
                    { 5, "10.0.0.26", "42:00:aa:00:00:12", null }
                });

            migrationBuilder.InsertData(
                table: "Resources",
                columns: new[] { "Id", "Address", "Description", "Name", "Port", "Protocol", "Type" },
                values: new object[,]
                {
                    { 1, "10.0.0.28", "", "Policy API", "8080", "HTTP", 0 },
                    { 2, "10.0.0.27", "", "Lab Server", "5432", "TCP", 0 }
                });

            migrationBuilder.InsertData(
                table: "Users",
                columns: new[] { "Id", "Name", "Role" },
                values: new object[,]
                {
                    { 1, "DHCP Server", "Server" },
                    { 2, "Hostapd AP", "Access point" },
                    { 3, "testuser", "User" }
                });

            migrationBuilder.InsertData(
                table: "DeviceResources",
                columns: new[] { "Id", "DeviceId", "ResourceId" },
                values: new object[,]
                {
                    { 1, 3, 1 },
                    { 2, 4, 2 },
                    { 3, 4, 2 }
                });

            migrationBuilder.InsertData(
                table: "Devices",
                columns: new[] { "Id", "Ip", "Mac", "UserId" },
                values: new object[,]
                {
                    { 1, "10.0.1.3", "42:00:aa:00:00:18", 1 },
                    { 2, "10.0.0.1", "42:00:aa:00:00:07", 2 }
                });

            migrationBuilder.InsertData(
                table: "Policies",
                columns: new[] { "Id", "Action", "FromUserId", "Priority", "ToResourceId" },
                values: new object[,]
                {
                    { 1, "Allow", 1, 1, 1 },
                    { 2, "Allow", 2, 1, 1 },
                    { 3, "Allow", 3, 1, 2 }
                });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DeleteData(
                table: "DeviceResources",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "DeviceResources",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "DeviceResources",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 5);

            migrationBuilder.DeleteData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 4);

            migrationBuilder.DeleteData(
                table: "Resources",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "Resources",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 1);

            migrationBuilder.DeleteData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 2);

            migrationBuilder.DeleteData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 3);
        }
    }
}
