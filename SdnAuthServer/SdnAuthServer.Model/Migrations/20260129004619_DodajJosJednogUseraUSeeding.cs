using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class DodajJosJednogUseraUSeeding : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.InsertData(
                table: "Resources",
                columns: new[] { "Id", "Address", "Description", "Name", "Port", "Protocol", "Type" },
                values: new object[] { 3, "10.0.0.26", "", "Db Server", "5432", "TCP", 0 });

            migrationBuilder.InsertData(
                table: "Users",
                columns: new[] { "Id", "Name", "Role" },
                values: new object[] { 5, "newuser", "User" });

            migrationBuilder.InsertData(
                table: "Policies",
                columns: new[] { "Id", "Action", "FromUserId", "Priority", "ToResourceId" },
                values: new object[] { 5, "allow", 5, 1, 2 });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DeleteData(
                table: "Policies",
                keyColumn: "Id",
                keyValue: 5);

            migrationBuilder.DeleteData(
                table: "Resources",
                keyColumn: "Id",
                keyValue: 3);

            migrationBuilder.DeleteData(
                table: "Users",
                keyColumn: "Id",
                keyValue: 5);
        }
    }
}
