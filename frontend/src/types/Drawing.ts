export interface Drawing {
  id: number;
  title: string;
  image_path: string;
  image_url: string;
  predicted_label: string | null;
  predicted_label_ja: string | null;
  created_at: string;
}