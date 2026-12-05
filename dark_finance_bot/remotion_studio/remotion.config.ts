import path from "path";
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);

Config.overrideWebpackConfig((currentConfiguration) => {
  const localModules = path.resolve(__dirname, "node_modules");
  const fallbackModules = path.resolve(__dirname, "../../remotion_renderer/node_modules");
  const existingModules = currentConfiguration.resolve?.modules ?? ["node_modules"];
  return {
    ...currentConfiguration,
    resolve: {
      ...currentConfiguration.resolve,
      modules: [localModules, fallbackModules, ...existingModules],
    },
  };
});
