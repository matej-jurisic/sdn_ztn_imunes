using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class ChangePolicyIdName : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.RenameColumn(
                name: "PolicyId",
                table: "Policies",
                newName: "Id");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.RenameColumn(
                name: "Id",
                table: "Policies",
                newName: "PolicyId");
        }
    }
}
