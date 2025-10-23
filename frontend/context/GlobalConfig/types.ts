import { GlobalConfig, GlobalConfigAction } from "@/types/global";
import { ActionDispatch } from "react";

export type GlobalConfigContextType = {
    globalConfig: GlobalConfig
    dispatch: ActionDispatch<[action: GlobalConfigAction]>
}