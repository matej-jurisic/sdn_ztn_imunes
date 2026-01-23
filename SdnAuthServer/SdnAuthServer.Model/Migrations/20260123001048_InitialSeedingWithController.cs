using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class InitialSeedingWithController : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DeleteData(
                table: "DeviceResources",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.InsertData(
                table: "Devices",
                columns: new[] { "Id", "Ip", "Mac", "UserId" },
                values: new object[] { 6, "10.0.2.21", "42:00:aa:00:00:16", null });

            migrationBuilder.UpdateData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 3,
                column: "ToResourceId",
                value: 1);

            migrationBuilder.UpdateData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 3,
                columns: new[] { "Name", "Role" },
                values: new object[] { "SDN Controller", "Controller" });

            migrationBuilder.InsertData(
                table: "Users",
                columns: new[] { "Id", "Name", "Role" },
                values: new object[] { 4, "testuser", "User" });

            migrationBuilder.InsertData(
                table: "Policies",
                columns: new[] { "Id", "Action", "FromUserId", "Priority", "ToResourceId" },
                values: new object[] { 4, "Allow", 4, 1, 2 });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DeleteData(
                table: "Devices",
                keyColumn: "Id",
                keyValue: 6);

            migrationBuilder.DeleteData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 4);

            migrationBuilder.DeleteData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 4);

            migrationBuilder.InsertData(
                table: "DeviceResources",
                columns: new[] { "Id", "DeviceId", "ResourceId" },
                values: new object[] { 3, 4, 2 });

            migrationBuilder.UpdateData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 3,
                column: "ToResourceId",
                value: 2);

            migrationBuilder.UpdateData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 3,
                columns: new[] { "Name", "Role" },
                values: new object[] { "testuser", "User" });
        }
    }
}
