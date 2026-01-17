using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class AddDeviceMacMigration : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "Mac",
                table: "Devices",
                type: "TEXT",
                nullable: false,
                defaultValue: "");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "Mac",
                table: "Devices");
        }
    }
}
