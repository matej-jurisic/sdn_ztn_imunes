using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace SdnAuthServer.Model.Migrations
{
    /// <inheritdoc />
    public partial class AddResourcesMigration : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_Policies_Devices_ToDeviceId",
                table: "Policies");

            migrationBuilder.DropColumn(
                name: "Description",
                table: "Policies");

            migrationBuilder.DropColumn(
                name: "Ports",
                table: "Policies");

            migrationBuilder.DropColumn(
                name: "Protocol",
                table: "Policies");

            migrationBuilder.RenameColumn(
                name: "ToDeviceId",
                table: "Policies",
                newName: "ToResourceId");

            migrationBuilder.RenameIndex(
                name: "IX_Policies_ToDeviceId",
                table: "Policies",
                newName: "IX_Policies_ToResourceId");

            migrationBuilder.CreateTable(
                name: "Resources",
                columns: table => new
                {
                    Id = table.Column<int>(type: "INTEGER", nullable: false)
                        .Annotation("Sqlite:Autoincrement", true),
                    Name = table.Column<string>(type: "TEXT", nullable: false),
                    Type = table.Column<int>(type: "INTEGER", nullable: false),
                    Address = table.Column<string>(type: "TEXT", nullable: false),
                    Protocol = table.Column<string>(type: "TEXT", nullable: false),
                    Port = table.Column<string>(type: "TEXT", nullable: false),
                    Description = table.Column<string>(type: "TEXT", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_Resources", x => x.Id);
                });

            migrationBuilder.CreateTable(
                name: "DeviceResources",
                columns: table => new
                {
                    Id = table.Column<int>(type: "INTEGER", nullable: false)
                        .Annotation("Sqlite:Autoincrement", true),
                    ResourceId = table.Column<int>(type: "INTEGER", nullable: false),
                    DeviceId = table.Column<int>(type: "INTEGER", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DeviceResources", x => x.Id);
                    table.ForeignKey(
                        name: "FK_DeviceResources_Devices_DeviceId",
                        column: x => x.DeviceId,
                        principalTable: "Devices",
                        principalColumn: "Id",
                        onDelete: ReferentialAction.Cascade);
                    table.ForeignKey(
                        name: "FK_DeviceResources_Resources_ResourceId",
                        column: x => x.ResourceId,
                        principalTable: "Resources",
                        principalColumn: "Id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateIndex(
                name: "IX_DeviceResources_DeviceId",
                table: "DeviceResources",
                column: "DeviceId");

            migrationBuilder.CreateIndex(
                name: "IX_DeviceResources_ResourceId",
                table: "DeviceResources",
                column: "ResourceId");

            migrationBuilder.AddForeignKey(
                name: "FK_Policies_Resources_ToResourceId",
                table: "Policies",
                column: "ToResourceId",
                principalTable: "Resources",
                principalColumn: "Id",
                onDelete: ReferentialAction.Cascade);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_Policies_Resources_ToResourceId",
                table: "Policies");

            migrationBuilder.DropTable(
                name: "DeviceResources");

            migrationBuilder.DropTable(
                name: "Resources");

            migrationBuilder.RenameColumn(
                name: "ToResourceId",
                table: "Policies",
                newName: "ToDeviceId");

            migrationBuilder.RenameIndex(
                name: "IX_Policies_ToResourceId",
                table: "Policies",
                newName: "IX_Policies_ToDeviceId");

            migrationBuilder.AddColumn<string>(
                name: "Description",
                table: "Policies",
                type: "TEXT",
                nullable: false,
                defaultValue: "");

            migrationBuilder.AddColumn<string>(
                name: "Ports",
                table: "Policies",
                type: "TEXT",
                nullable: false,
                defaultValue: "");

            migrationBuilder.AddColumn<string>(
                name: "Protocol",
                table: "Policies",
                type: "TEXT",
                nullable: false,
                defaultValue: "");

            migrationBuilder.AddForeignKey(
                name: "FK_Policies_Devices_ToDeviceId",
                table: "Policies",
                column: "ToDeviceId",
                principalTable: "Devices",
                principalColumn: "Id",
                onDelete: ReferentialAction.Cascade);
        }
    }
}
