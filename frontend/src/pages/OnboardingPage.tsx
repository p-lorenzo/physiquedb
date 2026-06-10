import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  UploadCloud,
  ChevronRight,
  User,
  Activity,
  Dumbbell,
  Scale,
  Ruler,
  Mail,
} from "lucide-react";
import api from "@/lib/api";
import axios from "axios";
import { useAuthStore } from "@/lib/authStore";
import { useTranslation } from "react-i18next";
import { CustomSelect } from "@/components/ui/CustomSelect";

export default function OnboardingPage() {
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
      setError(t("ui.onboarding.errorNoImage"));
      return;
    }

    setIsLoading(true);
    setError("");

    const fd = new FormData();
    Object.entries(formData).forEach(([k, v]) => fd.append(k, v));
    fd.append("image", image);

    try {
      const res = await api.post("/api/quiz/onboarding", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      // Pass the optimized image and form data to the quiz
      navigate("/quiz/session", {
        state: {
          onboardingData: formData,
          optimizedImage: res.data.optimized_image,
        },
      });
    } catch (err: unknown) {
      console.error(err);
      if (axios.isAxiosError(err)) {
        setError(
          err.response?.data?.detail ||
            t("ui.onboarding.errorOnboarding")
        );
      } else {
        setError(t("ui.onboarding.errorUnknown"));
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-br from-neutral-950 via-neutral-900 to-neutral-950">
      <div className="max-w-xl w-full bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-8 shadow-2xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-emerald-400 to-cyan-400">
            {t("ui.onboarding.title")}
          </h1>
          <p className="text-neutral-400 mt-2">
            {t("ui.onboarding.subtitle")}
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
            <div className="relative group rounded-2xl overflow-hidden border-2 border-dashed border-neutral-700 hover:border-emerald-500/50 transition-colors bg-neutral-950/50">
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
                      <UploadCloud className="w-8 h-8 text-emerald-400" />
                    </div>
                    <p className="font-medium text-neutral-200">
                      {t("ui.onboarding.dragDrop")}
                    </p>
                    <p className="text-sm text-neutral-500 mt-1">
                      {t("ui.onboarding.fileType")}
                    </p>
                  </>
                )}
                {imagePreview && (
                  <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center pointer-events-none">
                    <p className="font-medium text-white shadow-lg">
                      {t("ui.onboarding.changePhoto")}
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Inputs Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Mail className="w-3.5 h-3.5" /> {t("ui.onboarding.email")}
                </label>
                <input
                  required
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  readOnly={!!user}
                  className={`w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50 ${user ? 'opacity-50 cursor-not-allowed' : ''}`}
                  placeholder={t("ui.onboarding.emailPlaceholder")}
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Activity className="w-3.5 h-3.5" /> {t("ui.onboarding.age")}
                </label>
                <input
                  required
                  type="number"
                  min="13"
                  max="120"
                  name="age"
                  value={formData.age}
                  onChange={handleChange}
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <User className="w-3.5 h-3.5" /> {t("ui.onboarding.gender")}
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
                  <Dumbbell className="w-3.5 h-3.5" /> {t("ui.onboarding.muscleLevel")}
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
                  <Ruler className="w-3.5 h-3.5" /> {t("ui.onboarding.height")}
                </label>
                <input
                  required
                  type="number"
                  min="100"
                  max="250"
                  name="height"
                  value={formData.height}
                  onChange={handleChange}
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-semibold text-neutral-400 uppercase tracking-wider flex items-center gap-2">
                  <Scale className="w-3.5 h-3.5" /> {t("ui.onboarding.weight")}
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
                  className="w-full bg-neutral-950 border border-neutral-800 rounded-xl px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full relative group overflow-hidden rounded-xl p-[1px]"
          >
            <span className="absolute inset-0 bg-gradient-to-r from-emerald-500 to-cyan-500 opacity-70 group-hover:opacity-100 transition-opacity"></span>
            <div className="relative flex items-center justify-center gap-2 bg-neutral-950/80 backdrop-blur-sm px-6 py-4 rounded-xl text-white font-medium transition-colors group-hover:bg-transparent">
              {isLoading ? t("ui.onboarding.creating") : t("ui.onboarding.startQuiz")}
              {!isLoading && (
                <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              )}
            </div>
          </button>
        </form>
      </div>
    </div>
  );
}
