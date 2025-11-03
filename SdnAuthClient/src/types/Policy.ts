import type { Resource } from "./Resource";
import type { User } from "./User";

export interface Policy {
    id: number;
    fromUser: User;
    toResource: Resource;
    action?: string;
    priority: number;
}
