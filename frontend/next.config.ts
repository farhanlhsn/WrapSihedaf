import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactCompiler: true,
  // Bundel server mandiri (.next/standalone) untuk image Docker yang kecil.
  output: "standalone",
};

export default nextConfig;
