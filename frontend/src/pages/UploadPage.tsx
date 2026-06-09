import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  UploadCloud,
  User,
  Activity,
  Dumbbell,
  Scale,
  Ruler,
  Mail,
  Percent,
} from "lucide-react";
import api from "@/lib/api";
import axios from "axios";
import { useAuthStore } from "@/lib/authStore";
import { useTranslation } from "react-i18next";
import { CustomSelect } from "@/components/ui/CustomSelect";

export default function UploadPage() {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { t } = useTranslation();

  const [formData, setFormData] = useState({
    email: user?.email || "",
    age: "25",
    gender: "male",
    height: "175",
    weight: "75",
    muscle_tier: "intermediate",
    bf_value: "",
  });

  const [image, setImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>,
  ) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSelectChange = (name: string, value: string) => {
    setFormData({ ...formData, [name]: value });
  };

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setImage(file);
      setImagePreview(URL.createObjectURL(file));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!image) {
      setError(t("ui.upload.errorNoImage"));
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      // Step 1: Validate image via onboarding
      const fd = new FormData();
      fd.append("email", formData.email);
      fd.append("age", formData.age);
      fd.append("gender", formData.gender);
      fd.append("height", formData.height);
      fd.append("weight", formData.weight);
      fd.append("muscle_tier", formData.muscle_tier);
      fd.append("image", image);

      const onboardingRes = await api.post("/api/upload/onboarding", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      const optimizedImage = onboardingRes.data.optimized_image;

      // Step 2: Complete upload
      const completePayload: Record<string, unknown> = {
        email: formData.email,
        age: parseInt(formData.age),
        gender: formData.gender,
        height: parseFloat(formData.height),
        weight: parseFloat(formData.weight),
        muscle_tier: formData.muscle_tier,
        image_base64: optimizedImage,
      };

      // Add BF value only if provided
      const bfVal = parseFloat(formData.bf_value);
      if (formData.bf_value.trim() !== "" && !isNaN(bfVal)) {
        completePayload.bf_value = bfVal;
      }

      await api.post("/api/upload/complete", completePayload);

      // Redirect to gallery
      navigate("/gallery");
    } catch (err: unknown) {
      console.error(err);
      if (axios.isAxiosError(err)) {
        setError(
          err.response?.data?.detail ||
            t("ui.upload.errorUpload"),
        );
      } else {
        setError(t("ui.upload.errorUnknown"));
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-neutral-900 to-neutral-950">
      <div className="max-w-xl w-full bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-2xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-violet-400">
            {t("ui.upload.title")}
          </h1>
          <p className="text-neutral-400 mt-2">
            {t("ui.upload.subtitle")}
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm text-center">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-4">
            {/* Image Dropzone */}
            <div className="relative group rounded-2xl overflow-hidden border-2 border-dashed border-neutral-700 hover:border-blue-500/50 transition-colors bg-neutral-950/50">
              <input
                type="file"
                accept="image/*"
                onChange={handleImageChange}
                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
              />
              <div className="h-64 flex flex-col items-center justify-center p-6 text-center">
                {imagePreview ? (
                  <img
                    src={imagePreview}
                    alt="Preview"
                    className="absolute inset-0 w-full h-full object-cover opacity-80"
                  />
                ) : (
                  <>
                    <div className="p-4 rounded-full bg-neutral-800 mb-4 group-hover:scale-110 transition-transform">
                      <UploadCloud className="w-8 h-8 text-blue-400" />
                    </div>
                    <p className="font-medium text-neutral-200">
                      {t("ui.upload.dragDrop")}
                    </p>
                    <p className="text-sm text-neutral-500 mt-1">
                      {t("ui.upload.fileType")}
                    </p>
                  </>
                )}
                {imagePreview && (
                  <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center pointer-events-none">
                    <p className="font-medium text-white shadow-lg">
                      {t("ui.upload.changePhoto")}
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Inputs Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Mail className="w-3.5 h-3.5" /> {t("ui.upload.email")}
                </label>
                <input
                  required
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  readOnly={!!user}
                  className={`w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50 ${user ? 'opacity-50 cursor-not-allowed' : ''}`}
                  placeholder={t("ui.upload.emailPlaceholder")}
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Activity className="w-3.5 h-3.5" /> {t("ui.upload.age")}
                </label>
                <input
                  required
                  type="number"
                  min="13"
                  max="120"
                  name="age"
                  value={formData.age}
                  onChange={handleChange}
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <User className="w-3.5 h-3.5" /> {t("ui.upload.gender")}
                </label>
                <CustomSelect
                  value={formData.gender}
                  onChange={(val) => handleSelectChange('gender', val)}
                  buttonClassName="bg-neutral-950 px-4 py-3"
                  options={[
                    { value: "male", label: t("ui.common.male") },
                    { value: "female", label: t("ui.common.female") }
                  ]}
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Dumbbell className="w-3.5 h-3.5" /> {t("ui.upload.muscleLevel")}
                </label>
                <CustomSelect
                  value={formData.muscle_tier}
                  onChange={(val) => handleSelectChange('muscle_tier', val)}
                  buttonClassName="bg-neutral-950 px-4 py-3"
                  options={[
                    { value: "beginner", label: t("ui.common.beginner") },
                    { value: "intermediate", label: t("ui.common.intermediate") },
                    { value: "advanced", label: t("ui.common.advanced") },
                    { value: "elite", label: t("ui.common.elite") }
                  ]}
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Ruler className="w-3.5 h-3.5" /> {t("ui.upload.height")}
                </label>
                <input
                  required
                  type="number"
                  min="100"
                  max="250"
                  name="height"
                  value={formData.height}
                  onChange={handleChange}
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Scale className="w-3.5 h-3.5" /> {t("ui.upload.weight")}
                </label>
                <input
                  required
                  type="number"
                  min="30"
                  max="300"
                  step="0.1"
                  name="weight"
                  value={formData.weight}
                  onChange={handleChange}
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50"
                />
              </div>
            </div>

            {/* BF% Estimate (optional) */}
            <div className="space-y-2 p-4 bg-blue-500/5 border border-blue-500/20 rounded-2xl">
              <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                <Percent className="w-3.5 h-3.5" /> {t("ui.upload.bfLabel")}
              </label>
              <input
                type="number"
                min="2"
                max="60"
                step="0.1"
                name="bf_value"
                value={formData.bf_value}
                onChange={handleChange}
                placeholder={t("ui.upload.bfPlaceholder")}
                className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/50"
              />
              <p className="text-xs text-neutral-500 leading-relaxed">
                {t("ui.upload.bfDescription")}
              </p>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full relative group overflow-hidden rounded-xl p-[1px]"
          >
            <span className="absolute inset-0 bg-gradient-to-r from-blue-500 to-violet-500 opacity-70 group-hover:opacity-100 transition-opacity"></span>
            <div className="relative flex items-center justify-center gap-2 bg-neutral-950/80 backdrop-blur-sm px-6 py-4 rounded-xl text-white font-medium transition-colors group-hover:bg-transparent">
              {isLoading ? t("ui.upload.submitting") : t("ui.upload.submit")}
            </div>
          </button>
        </form>
      </div>
    </div>
  );
}
