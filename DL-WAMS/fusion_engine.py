import torch
import torch.nn as nn

class UniversalFusionModel(nn.Module):
    def __init__(self, model_list, device):
        super(UniversalFusionModel, self).__init__()
        self.models = nn.ModuleList(model_list)
        self.device = device
        
        # 1. Automatically calculate the total size of all features combined
        total_feature_dim = 0
        for m in model_list:
            total_feature_dim += self._get_feature_size(m)
        
        print(f"✅ Fusion Head initialized. Total input features: {total_feature_dim}")

        # 2. The "Unified Brain" (The single model that learns from all features)
        self.fusion_head = nn.Sequential(
            nn.Linear(total_feature_dim, 512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, 128),
            nn.ReLU(),
            nn.Linear(128, 2) # Shoplifting vs Normal
        )

    def _get_feature_size(self, model):
        """Helper to find the output size of a model's feature layer."""
        # Most models in your stack (I3D, EfficientNet) end with a layer 
        # that outputs 256, 512, or 1280 features.
        # We find the last Linear layer or use a dummy input to check.
        if hasattr(model, 'fc'): return model.fc.in_features
        if hasattr(model, 'classifier') and isinstance(model.classifier, nn.Linear):
            return model.classifier.in_features
        return 1280 # Default for EfficientNet-B0

    def forward(self, x_3d, x_2d):
        features = []
        
        for m in self.models:
            # Logic: If model is 3D (I3D), give it the video clip
            # If model is 2D (EfficientNet), give it the middle frame
            if "SimpleI3D" in str(type(m)):
                feat = m.extract_features(x_3d) # You'll add this method to your class
            else:
                feat = m.extract_features(x_2d)
                
            features.append(feat.view(feat.size(0), -1))

        # Concatenate everything: [Model1_feats, Model2_feats, Model3_feats...]
        combined = torch.cat(features, dim=1)
        return self.fusion_head(combined)