
import streamlit as st
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.data import Data
from torch_geometric.nn import GATConv, global_add_pool
from rdkit import Chem
from rdkit.Chem import Draw, Descriptors, Crippen, rdMolDescriptors
import io
from PIL import Image

st.set_page_config(
    page_title="OcuPredict - AI Eye Irritation Predictor",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with Animations & Gradients
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        border-radius: 5px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #764ba2 0%, #667eea 100%);
    }
    
    /* Main Header with Gradient */
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        animation: fadeInDown 0.8s ease-in-out;
    }
    
    .sub-header {
        font-size: 1.3rem;
        text-align: center;
        color: #555;
        margin-bottom: 2.5rem;
        font-weight: 300;
        animation: fadeInUp 1s ease-in-out;
    }
    
    /* Animated Gradient Background for Sections */
    .gradient-section {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        padding: 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        border: 1px solid #e0e0e0;
        animation: slideInUp 0.6s ease-in-out;
    }
    
    /* Prediction Result Cards */
    .prediction-card {
        padding: 2.5rem;
        border-radius: 20px;
        margin: 2rem 0;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        animation: scaleIn 0.5s ease-in-out;
        position: relative;
        overflow: hidden;
    }
    
    .prediction-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 4px;
    }
    
    .irritant-card {
        background: linear-gradient(135deg, #fff5f5 0%, #ffe5e5 100%);
        border: 2px solid #ff6b6b;
    }
    
    .irritant-card::before {
        background: linear-gradient(90deg, #ff6b6b 0%, #ee5a6f 100%);
    }
    
    .non-irritant-card {
        background: linear-gradient(135deg, #f0fff4 0%, #e6ffed 100%);
        border: 2px solid #51cf66;
    }
    
    .non-irritant-card::before {
        background: linear-gradient(90deg, #51cf66 0%, #37b24d 100%);
    }
    
    /* Metric Boxes with Hover Effect */
    .metric-box {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
        border: 1px solid #f0f0f0;
    }
    
    .metric-box:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(102,126,234,0.2);
    }
    
    /* Animated Button */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2.5rem;
        font-size: 1.1rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102,126,234,0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102,126,234,0.6);
    }
    
    /* Input Fields */
    .stTextInput > div > div > input {
        border-radius: 10px;
        border: 2px solid #e0e0e0;
        padding: 0.8rem;
        font-size: 1rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102,126,234,0.1);
    }
    
    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
        background-color: #f8f9fa;
        border: none;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Info/Warning/Success Boxes */
    .stAlert {
        border-radius: 12px;
        border-left: 4px solid;
        animation: slideInRight 0.5s ease-in-out;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea15 0%, #764ba215 100%);
    }
    
    [data-testid="stSidebar"] h1 {
        color: #667eea;
        font-weight: 700;
    }
    
    /* Progress Bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Example Buttons */
    .example-btn {
        display: inline-block;
        padding: 0.5rem 1rem;
        margin: 0.3rem;
        background: white;
        border: 2px solid #667eea;
        border-radius: 8px;
        color: #667eea;
        font-weight: 600;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .example-btn:hover {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        transform: translateY(-2px);
    }
    
    /* Animations */
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    /* Stats Cards on Homepage */
    .stat-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        border: 1px solid #f0f0f0;
    }
    
    .stat-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 10px 30px rgba(102,126,234,0.2);
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .stat-label {
        font-size: 1rem;
        color: #666;
        margin-top: 0.5rem;
    }
    
    /* Feature Cards */
    .feature-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        transition: all 0.3s ease;
        height: 100%;
        border: 1px solid #f0f0f0;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(102,126,234,0.15);
    }
    
    .feature-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    /* Molecule Image Container */
    .molecule-container {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        text-align: center;
    }
    
    /* Risk Factor Badge */
    .risk-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        margin: 0.3rem;
        border-radius: 20px;
        background: #fff3cd;
        border: 1px solid #ffc107;
        color: #856404;
        font-size: 0.9rem;
    }
    
    /* Toxic Group Badge */
    .toxic-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        margin: 0.3rem;
        border-radius: 20px;
        background: #f8d7da;
        border: 1px solid #dc3545;
        color: #721c24;
        font-size: 0.9rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# MODEL ARCHITECTURE (same as before)
# ============================================================================

class AttentionPooling(nn.Module):
    def __init__(self, hidden_dim):
        super(AttentionPooling, self).__init__()
        self.attention_weights = nn.Linear(hidden_dim, 1)
        
    def forward(self, x, batch):
        attention_scores = self.attention_weights(x)
        attention_scores = torch.softmax(attention_scores, dim=0)
        weighted_features = x * attention_scores
        pooled = global_add_pool(weighted_features, batch)
        return pooled, attention_scores

class AdvancedEyeIrritationGNN(nn.Module):
    def __init__(self, atom_input_dim=14, edge_input_dim=4, hidden_dim=128, num_descriptors=15):
        super(AdvancedEyeIrritationGNN, self).__init__()
        
        self.gat1 = GATConv(atom_input_dim, hidden_dim, heads=4, concat=True, edge_dim=edge_input_dim)
        self.gat2 = GATConv(hidden_dim * 4, hidden_dim, heads=4, concat=True, edge_dim=edge_input_dim)
        self.gat3 = GATConv(hidden_dim * 4, hidden_dim, heads=1, concat=False, edge_dim=edge_input_dim)
        
        self.attention_pool = AttentionPooling(hidden_dim)
        self.descriptor_fc = nn.Linear(num_descriptors, 32)
        
        self.fusion_fc1 = nn.Linear(hidden_dim + 32, 64)
        self.fusion_fc2 = nn.Linear(64, 32)
        self.output = nn.Linear(32, 1)
        
        self.dropout = nn.Dropout(0.4)
        self.batch_norm1 = nn.BatchNorm1d(hidden_dim * 4)
        self.batch_norm2 = nn.BatchNorm1d(hidden_dim * 4)
        
    def forward(self, data, descriptors=None):
        x, edge_index, edge_attr, batch = data.x, data.edge_index, data.edge_attr, data.batch
        
        x = F.elu(self.gat1(x, edge_index, edge_attr))
        x = self.batch_norm1(x)
        x = self.dropout(x)
        
        x = F.elu(self.gat2(x, edge_index, edge_attr))
        x = self.batch_norm2(x)
        x = self.dropout(x)
        
        x = F.elu(self.gat3(x, edge_index, edge_attr))
        
        graph_features, attention_scores = self.attention_pool(x, batch)
        
        if descriptors is not None:
            desc_features = F.relu(self.descriptor_fc(descriptors))
            desc_features = self.dropout(desc_features)
            combined = torch.cat([graph_features, desc_features], dim=1)
        else:
            combined = graph_features
        
        x = F.relu(self.fusion_fc1(combined))
        x = self.dropout(x)
        x = F.relu(self.fusion_fc2(x))
        x = self.output(x)
        
        return x, attention_scores

# ============================================================================
# TOXIC GROUPS & HELPER FUNCTIONS (same as before)
# ============================================================================

TOXIC_SUBSTRUCTURES = {
    'aldehyde': '[CH]=O',
    'acyl_halide': '[CX3](=[OX1])[F,Cl,Br,I]',
    'anhydride': '[CX3](=[OX1])[OX2][CX3](=[OX1])',
    'epoxide': 'C1OC1',
    'aziridine': 'C1NC1',
    'peroxide': '[OX2][OX2]',
    'isocyanate': 'N=C=O',
    'isothiocyanate': 'N=C=S',
    'quaternary_ammonium': '[N+]([C])([C])([C])[C]',
    'sulfonyl_chloride': '[SX4](=[OX1])(=[OX1])[Cl]',
    'acid_chloride': '[CX3](=[OX1])[Cl]',
    'halogenated_alkyl': '[CX4][F,Cl,Br,I]',
    'carboxylic_acid': '[CX3](=O)[OX2H1]',
    'sulfonic_acid': '[SX4](=[OX1])(=[OX1])[OX2H]',
    'phenol': 'c[OH]',
    'primary_amine': '[NX3;H2][CX4]',
    'nitro': '[$([NX3](=O)=O),$([NX3+](=O)[O-])][!#8]',
    'nitroso': '[NX2]=O',
    'peroxy': '[OX2][OX2]',
}

def calculate_molecular_descriptors(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    def calc_fraction_csp3(mol):
        num_carbons = sum(1 for atom in mol.GetAtoms() if atom.GetSymbol() == 'C')
        if num_carbons == 0:
            return 0.0
        num_csp3 = sum(1 for atom in mol.GetAtoms() 
                       if atom.GetSymbol() == 'C' and atom.GetHybridization() == Chem.HybridizationType.SP3)
        return num_csp3 / num_carbons
    
    descriptors = {
        'logP': Crippen.MolLogP(mol),
        'MR': Crippen.MolMR(mol),
        'MW': Descriptors.MolWt(mol),
        'HeavyAtomCount': Descriptors.HeavyAtomCount(mol),
        'NumRotatableBonds': Descriptors.NumRotatableBonds(mol),
        'NumHDonors': Descriptors.NumHDonors(mol),
        'NumHAcceptors': Descriptors.NumHAcceptors(mol),
        'TPSA': Descriptors.TPSA(mol),
        'LabuteASA': Descriptors.LabuteASA(mol),
        'NumValenceElectrons': Descriptors.NumValenceElectrons(mol),
        'NumAromaticRings': Descriptors.NumAromaticRings(mol),
        'NumSaturatedRings': Descriptors.NumSaturatedRings(mol),
        'NumAliphaticRings': Descriptors.NumAliphaticRings(mol),
        'FractionCsp3': calc_fraction_csp3(mol),
        'LipinskiFailures': sum([
            Descriptors.MolWt(mol) > 500,
            Crippen.MolLogP(mol) > 5,
            Descriptors.NumHDonors(mol) > 5,
            Descriptors.NumHAcceptors(mol) > 10
        ]),
    }
    
    return descriptors

def detect_toxic_groups(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return {}
    
    toxic_groups_found = {}
    for name, smarts in TOXIC_SUBSTRUCTURES.items():
        pattern = Chem.MolFromSmarts(smarts)
        if pattern and mol.HasSubstructMatch(pattern):
            matches = mol.GetSubstructMatches(pattern)
            toxic_groups_found[name] = len(matches)
    
    return toxic_groups_found

def smiles_to_enhanced_graph(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    atom_features = []
    for atom in mol.GetAtoms():
        try:
            total_valence = atom.GetValence()
            explicit_valence = atom.GetValence(getExplicit=True)
            implicit_valence = total_valence - explicit_valence
        except:
            implicit_valence = 0
        
        features = [
            atom.GetAtomicNum(),
            atom.GetDegree(),
            atom.GetFormalCharge(),
            atom.GetHybridization().real,
            atom.GetIsAromatic() * 1.0,
            atom.GetTotalNumHs(),
            implicit_valence,
            atom.GetNumRadicalElectrons(),
            atom.IsInRing() * 1.0,
            atom.GetChiralTag().real,
            atom.GetMass(),
            {'C': 2.55, 'N': 3.04, 'O': 3.44, 'F': 3.98, 'S': 2.58, 'Cl': 3.16}.get(atom.GetSymbol(), 2.0),
            (atom.GetSymbol() not in ['C', 'H']) * 1.0,
            (atom.GetSymbol() in ['O', 'N', 'F', 'Cl']) * 1.0,
        ]
        atom_features.append(features)
    
    x = torch.tensor(atom_features, dtype=torch.float)
    
    edge_indices = []
    edge_features = []
    
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        
        bond_type = bond.GetBondTypeAsDouble()
        is_conjugated = bond.GetIsConjugated() * 1.0
        is_aromatic = bond.GetIsAromatic() * 1.0
        in_ring = bond.IsInRing() * 1.0
        
        bond_feat = [bond_type, is_conjugated, is_aromatic, in_ring]
        
        edge_indices.append([i, j])
        edge_features.append(bond_feat)
        edge_indices.append([j, i])
        edge_features.append(bond_feat)
    
    if len(edge_indices) == 0:
        edge_index = torch.zeros((2, 0), dtype=torch.long)
        edge_attr = torch.zeros((0, 4), dtype=torch.float)
    else:
        edge_index = torch.tensor(edge_indices, dtype=torch.long).t()
        edge_attr = torch.tensor(edge_features, dtype=torch.float)
    
    return Data(x=x, edge_index=edge_index, edge_attr=edge_attr)

def draw_molecule(smiles, size=(400, 400)):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    img = Draw.MolToImage(mol, size=size)
    return img

@st.cache_resource
def load_model():
    model = AdvancedEyeIrritationGNN(
        atom_input_dim=14,
        edge_input_dim=4,
        hidden_dim=128,
        num_descriptors=15
    )
    
    try:
        model.load_state_dict(torch.load('ocupredict_advanced.pth', map_location='cpu'))
        model.eval()
        return model, True
    except:
        st.warning("⚠️ Model weights not found. Running in demo mode.")
        return model, False

def predict_irritation(model, smiles):
    descriptors_dict = calculate_molecular_descriptors(smiles)
    if descriptors_dict is None:
        return None, "Invalid SMILES string"
    
    toxic_groups = detect_toxic_groups(smiles)
    
    graph = smiles_to_enhanced_graph(smiles)
    if graph is None:
        return None, "Could not convert SMILES to molecular graph"
    
    graph.batch = torch.zeros(graph.x.size(0), dtype=torch.long)
    descriptors = torch.tensor(list(descriptors_dict.values()), dtype=torch.float).unsqueeze(0)
    
    with torch.no_grad():
        out, attention_scores = model(graph, descriptors)
        prob = torch.sigmoid(out).item()
        pred = 1 if prob > 0.5 else 0
    
    result = {
        'prediction': pred,
        'probability': prob,
        'label': 'Eye Irritant' if pred == 1 else 'Non-Irritant',
        'confidence': prob if pred == 1 else (1 - prob),
        'toxic_groups': toxic_groups,
        'molecular_properties': descriptors_dict,
        'risk_factors': []
    }
    
    if toxic_groups:
        result['risk_factors'].append(f"Contains {len(toxic_groups)} toxic functional groups")
    
    if descriptors_dict['logP'] > 5:
        result['risk_factors'].append(f"High lipophilicity (logP={descriptors_dict['logP']:.2f})")
    
    if descriptors_dict['MW'] < 200:
        result['risk_factors'].append(f"Low molecular weight ({descriptors_dict['MW']:.1f})")
    
    if descriptors_dict['NumHDonors'] > 3 or descriptors_dict['NumHAcceptors'] > 5:
        result['risk_factors'].append("High hydrogen bonding capacity")
    
    return result, None

# ============================================================================
# STREAMLIT APP
# ============================================================================

def main():
    # Enhanced Sidebar
    with st.sidebar:
        st.markdown("# 👁️ OcuPredict")
        st.markdown("*AI-Powered Eye Safety*")
        st.markdown("---")
        
        page = st.radio(
            "**Navigation**",
            ["🏠 Home", "🔬 Predict", "📊 Batch", "📈 Performance", "ℹ️ About"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.markdown("### 📊 Model Statistics")
        
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-number">2,299</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">Chemicals Trained</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-number">93%</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">Test Accuracy</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="stat-card">', unsafe_allow_html=True)
        st.markdown('<div class="stat-number">0.98</div>', unsafe_allow_html=True)
        st.markdown('<div class="stat-label">ROC-AUC Score</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    model, model_loaded = load_model()
    
    # ========================================================================
    # HOME PAGE - Enhanced Design
    # ========================================================================
    
    if page == "🏠 Home":
        st.markdown('<div class="main-header">👁️ OcuPredict</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">AI-Powered Eye Irritation Prediction | Eliminating Animal Testing</div>', unsafe_allow_html=True)
        
        # Hero Section with Feature Cards
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.markdown('<div class="feature-icon">🎯</div>', unsafe_allow_html=True)
            st.markdown("### **Purpose**")
            st.markdown("Predict eye irritation from molecular structure using advanced Graph Neural Networks, eliminating the need for animal testing.")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.markdown('<div class="feature-icon">🧬</div>', unsafe_allow_html=True)
            st.markdown("### **Technology**")
            st.markdown("Graph Attention Networks analyze molecular topology, atom features, and chemical descriptors for accurate predictions.")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="feature-card">', unsafe_allow_html=True)
            st.markdown('<div class="feature-icon">📊</div>', unsafe_allow_html=True)
            st.markdown("### **Performance**")
            st.markdown("**93% accuracy**, **98.9% recall**, and **0.98 ROC-AUC** validated with rigorous testing protocols.")
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Quick Start Section
        st.markdown('<div class="gradient-section">', unsafe_allow_html=True)
        st.markdown("## 🚀 Quick Start Guide")
        
        steps_col1, steps_col2 = st.columns(2)
        
        with steps_col1:
            st.markdown("""
            **Step 1:** Enter a SMILES string  
            **Step 2:** Click 'Predict Irritation'  
            **Step 3:** View results & explanations  
            """)
        
        with steps_col2:
            st.markdown("""
            **💡 Tip:** Use the example buttons  
            **📁 Batch Mode:** Upload CSV files  
            **📊 Reports:** Get detailed analysis  
            """)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Example SMILES Table
        st.markdown("## 📝 Example Molecules")
        examples_df = pd.DataFrame({
            'Chemical': ['Ethanol', 'Acetic Acid', 'Phenol', 'Aspirin', 'Caffeine'],
            'SMILES': ['CCO', 'CC(=O)O', 'c1ccccc1O', 'CC(=O)Oc1ccccc1C(=O)O', 'CN1C=NC2=C1C(=O)N(C(=O)N2C)C'],
            'Use Case': ['Solvent', 'Preservative', 'Disinfectant', 'Analgesic', 'Stimulant']
        })
        st.dataframe(examples_df, use_container_width=True, hide_index=True)
    
    # ========================================================================
    # PREDICTION PAGE - Beautiful Enhanced UI
    # ========================================================================
    
    elif page == "🔬 Predict":
        st.markdown('<div class="main-header">🔬 Single Molecule Prediction</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Enter a SMILES string to predict eye irritation</div>', unsafe_allow_html=True)
        
        # Info Box
        st.info("💡 **What is SMILES?** Simplified Molecular Input Line Entry System - a text notation for chemical structures. Get SMILES from PubChem, ChemSpider, or use our examples below.")
        
        # Example Buttons Row
        st.markdown("### 🧪 Try These Examples")
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("🥃 Ethanol", use_container_width=True):
                st.session_state.smiles_input = "CCO"
        with col2:
            if st.button("🧪 Acetic Acid", use_container_width=True):
                st.session_state.smiles_input = "CC(=O)O"
        with col3:
            if st.button("🧴 Phenol", use_container_width=True):
                st.session_state.smiles_input = "c1ccccc1O"
        with col4:
            if st.button("💊 Aspirin", use_container_width=True):
                st.session_state.smiles_input = "CC(=O)Oc1ccccc1C(=O)O"
        with col5:
            if st.button("☕ Caffeine", use_container_width=True):
                st.session_state.smiles_input = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"
        
        st.markdown("---")
        
        # Input Section
        smiles_input = st.text_input(
            "**Enter SMILES String:**",
            value=st.session_state.get('smiles_input', ''),
            placeholder="e.g., CCO (Ethanol) or c1ccccc1O (Phenol)",
            help="Paste a SMILES string or use the example buttons above"
        )
        
        # Predict Button
        if st.button("🔍 **Predict Irritation**", type="primary", use_container_width=True):
            if not smiles_input:
                st.error("⚠️ Please enter a SMILES string!")
            else:
                with st.spinner("🧬 Analyzing molecular structure..."):
                    result, error = predict_irritation(model, smiles_input)
                    
                    if error:
                        st.error(f"❌ **Error:** {error}")
                    else:
                        # Results Section
                        st.markdown("---")
                        st.markdown("## 📋 Prediction Results")
                        
                        # Main Prediction Card
                        card_class = "irritant-card" if result['prediction'] == 1 else "non-irritant-card"
                        st.markdown(f'<div class="prediction-card {card_class}">', unsafe_allow_html=True)
                        
                        result_col1, result_col2 = st.columns([1, 2])
                        
                        with result_col1:
                            # Molecule Image
                            st.markdown('<div class="molecule-container">', unsafe_allow_html=True)
                            img = draw_molecule(smiles_input, size=(350, 350))
                            if img:
                                st.image(img, use_column_width=True)
                            st.markdown(f"**SMILES:** `{smiles_input}`")
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        with result_col2:
                            # Prediction Details
                            if result['prediction'] == 1:
                                st.markdown("# ⚠️ **Eye Irritant Detected**")
                            else:
                                st.markdown("# ✅ **Non-Irritant (Safe)**")
                            
                            st.markdown(f"### Confidence: **{result['confidence']*100:.1f}%**")
                            st.progress(result['confidence'])
                            
                            st.markdown("---")
                            
                            # Quick Stats
                            quick_col1, quick_col2, quick_col3 = st.columns(3)
                            with quick_col1:
                                st.metric("Prediction", result['label'])
                            with quick_col2:
                                toxic_count = len(result['toxic_groups'])
                                st.metric("Toxic Groups", toxic_count)
                            with quick_col3:
                                risk_count = len(result['risk_factors'])
                                st.metric("Risk Factors", risk_count)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Detailed Tabs
                        st.markdown("---")
                        tab1, tab2, tab3 = st.tabs(["⚠️ **Risk Analysis**", "🧪 **Molecular Properties**", "☢️ **Chemical Groups**"])
                        
                        with tab1:
                            st.markdown("### Risk Factor Assessment")
                            
                            if result['risk_factors']:
                                for idx, factor in enumerate(result['risk_factors'], 1):
                                    st.markdown(f'<div class="risk-badge">⚠️ {factor}</div>', unsafe_allow_html=True)
                            else:
                                st.success("✅ **No major risk factors identified** - Molecular properties within safe ranges")
                            
                            st.markdown("---")
                            st.markdown("#### Understanding Risk Factors")
                            with st.expander("📖 What do these mean?"):
                                st.markdown("""
                                - **High lipophilicity (logP > 5):** Molecule may penetrate eye tissues more easily
                                - **Low molecular weight (< 200):** Higher volatility, may evaporate and irritate
                                - **Toxic functional groups:** Chemical groups known to cause irritation
                                - **High H-bonding:** May disrupt the tear film or interact with proteins
                                """)
                        
                        with tab2:
                            st.markdown("### Molecular Descriptors")
                            
                            props = result['molecular_properties']
                            
                            prop_col1, prop_col2, prop_col3 = st.columns(3)
                            
                            with prop_col1:
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**Molecular Weight**", f"{props['MW']:.2f} g/mol")
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**LogP (Lipophilicity)**", f"{props['logP']:.2f}")
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**H-Bond Donors**", int(props['NumHDonors']))
                                st.markdown('</div>', unsafe_allow_html=True)
                            
                            with prop_col2:
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**H-Bond Acceptors**", int(props['NumHAcceptors']))
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**TPSA**", f"{props['TPSA']:.2f} Ų")
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**Rotatable Bonds**", int(props['NumRotatableBonds']))
                                st.markdown('</div>', unsafe_allow_html=True)
                            
                            with prop_col3:
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**Aromatic Rings**", int(props['NumAromaticRings']))
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**Heavy Atoms**", int(props['HeavyAtomCount']))
                                st.markdown('</div>', unsafe_allow_html=True)
                                
                                st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                                st.metric("**Lipinski Failures**", int(props['LipinskiFailures']))
                                st.markdown('</div>', unsafe_allow_html=True)
                            
                            with st.expander("📊 View All Properties"):
                                props_df = pd.DataFrame(props.items(), columns=['Property', 'Value'])
                                props_df['Value'] = props_df['Value'].apply(lambda x: f"{x:.4f}" if isinstance(x, float) else x)
                                st.dataframe(props_df, use_container_width=True, hide_index=True)
                        
                        with tab3:
                            st.markdown("### Toxic Functional Groups")
                            
                            if result['toxic_groups']:
                                st.warning(f"⚠️ **Found {len(result['toxic_groups'])} toxic functional group(s)**")
                                
                                for group, count in result['toxic_groups'].items():
                                    st.markdown(f'<div class="toxic-badge">☢️ {group.replace("_", " ").title()} (×{count})</div>', unsafe_allow_html=True)
                                
                                st.markdown("---")
                                
                                toxic_df = pd.DataFrame([
                                    {'Functional Group': k.replace('_', ' ').title(), 'Count': v, 'Risk': '⚠️ High'}
                                    for k, v in result['toxic_groups'].items()
                                ])
                                st.dataframe(toxic_df, use_container_width=True, hide_index=True)
                                
                            else:
                                st.success("✅ **No toxic functional groups detected**")
                                st.info("This molecule does not contain any of the 19 known irritant chemical groups in our database.")
    
    # ========================================================================
    # BATCH PREDICTION PAGE
    # ========================================================================
    
    elif page == "📊 Batch":
        st.markdown('<div class="main-header">📊 Batch Prediction</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Upload CSV file with multiple molecules</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="gradient-section">', unsafe_allow_html=True)
        st.markdown("### 📁 CSV File Requirements")
        st.markdown("Your CSV file must contain a column named **'SMILES'** with molecular structures.")
        
        with st.expander("📋 See Example Format"):
            example_df = pd.DataFrame({
                'Chemical_Name': ['Ethanol', 'Acetic Acid', 'Phenol'],
                'SMILES': ['CCO', 'CC(=O)O', 'c1ccccc1O'],
                'CAS': ['64-17-5', '64-19-7', '108-95-2']
            })
            st.dataframe(example_df, hide_index=True)
            st.info("*Only the 'SMILES' column is required. Additional columns are preserved in results.*")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("**Choose CSV File**", type=['csv'])
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"✅ Successfully loaded **{len(df)}** chemicals")
                
                st.markdown("#### 👀 Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                
                smiles_col = None
                for col in df.columns:
                    if 'SMILES' in col.upper():
                        smiles_col = col
                        break
                
                if smiles_col is None:
                    st.error("❌ No 'SMILES' column found in CSV!")
                else:
                    st.info(f"✅ Using column: **'{smiles_col}'**")
                    
                    if st.button("🚀 **Run Batch Prediction**", type="primary", use_container_width=True):
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        results = []
                        
                        for idx, row in df.iterrows():
                            smiles = row[smiles_col]
                            
                            progress = (idx + 1) / len(df)
                            progress_bar.progress(progress)
                            status_text.text(f"Processing {idx + 1}/{len(df)}: {smiles}")
                            
                            result, error = predict_irritation(model, str(smiles))
                            
                            if error:
                                results.append({
                                    'SMILES': smiles,
                                    'Prediction': 'Error',
                                    'Confidence': 0,
                                    'Error': error
                                })
                            else:
                                results.append({
                                    'SMILES': smiles,
                                    'Prediction': result['label'],
                                    'Confidence': f"{result['confidence']*100:.1f}%",
                                    'Toxic_Groups': ', '.join(result['toxic_groups'].keys()) if result['toxic_groups'] else 'None',
                                    'LogP': f"{result['molecular_properties']['logP']:.2f}",
                                    'MW': f"{result['molecular_properties']['MW']:.2f}"
                                })
                        
                        progress_bar.empty()
                        status_text.empty()
                        
                        results_df = pd.DataFrame(results)
                        
                        if len(df.columns) > 1:
                            final_df = pd.concat([df, results_df], axis=1)
                        else:
                            final_df = results_df
                        
                        st.success("✅ **Batch prediction complete!**")
                        
                        st.markdown("### 📊 Results Summary")
                        
                        sum_col1, sum_col2, sum_col3 = st.columns(3)
                        
                        irritants = len([r for r in results if 'Irritant' in r['Prediction'] and 'Non' not in r['Prediction']])
                        non_irritants = len([r for r in results if 'Non-Irritant' in r['Prediction']])
                        errors = len([r for r in results if 'Error' in r['Prediction']])
                        
                        with sum_col1:
                            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                            st.metric("⚠️ Irritants", irritants)
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        with sum_col2:
                            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                            st.metric("✅ Non-Irritants", non_irritants)
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        with sum_col3:
                            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
                            st.metric("❌ Errors", errors)
                            st.markdown('</div>', unsafe_allow_html=True)
                        
                        st.markdown("### 📋 Detailed Results")
                        st.dataframe(final_df, use_container_width=True)
                        
                        csv = final_df.to_csv(index=False)
                        st.download_button(
                            label="📥 **Download Results CSV**",
                            data=csv,
                            file_name="ocupredict_batch_results.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
            
            except Exception as e:
                st.error(f"❌ Error processing file: {str(e)}")
    
    # ========================================================================
    # PERFORMANCE PAGE
    # ========================================================================
    
    elif page == "📈 Performance":
        st.markdown('<div class="main-header">📈 Model Performance</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Validation results and visualizations</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="gradient-section">', unsafe_allow_html=True)
        st.markdown("### 🏆 Test Set Performance")
        
        perf_col1, perf_col2, perf_col3, perf_col4 = st.columns(4)
        
        with perf_col1:
            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
            st.metric("**Accuracy**", "93.04%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with perf_col2:
            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
            st.metric("**Precision**", "85.29%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with perf_col3:
            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
            st.metric("**Recall**", "98.86%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with perf_col4:
            st.markdown('<div class="metric-box">', unsafe_allow_html=True)
            st.metric("**ROC-AUC**", "0.9814")
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 📊 Visualizations")
        
        viz_files = [
            ('confusion_matrix.png', 'Confusion Matrix'),
            ('roc_curve.png', 'ROC Curve'),
            ('training_history.png', 'Training History'),
            ('feature_importance.png', 'Feature Importance'),
        ]
        
        found_viz = False
        for filename, title in viz_files:
            try:
                import os
                if os.path.exists(filename):
                    st.markdown(f"#### {title}")
                    st.image(filename, use_column_width=True)
                    found_viz = True
            except:
                pass
        
        if not found_viz:
            st.info("📊 Visualization files not found in current directory.")
        
        st.markdown("---")
        
        st.markdown('<div class="gradient-section">', unsafe_allow_html=True)
        st.markdown("### 🧠 Model Architecture")
        st.markdown("""
        **Graph Attention Network (GAT) with Enhanced Features:**
        
        - 🔷 **3-layer GAT** with 4 attention heads per layer
        - 🔷 **14 atom-level features** (atomic number, charge, hybridization, aromaticity, etc.)
        - 🔷 **4 bond-level features** (bond type, conjugation, aromaticity, ring membership)
        - 🔷 **15 molecular descriptors** (logP, MW, TPSA, H-bonding, ring counts, etc.)
        - 🔷 **Attention pooling** mechanism for interpretability
        - 🔷 **Dropout & batch normalization** for regularization
        
        **Training Configuration:**
        - Dataset: 2,299 chemicals (80/10/10 split)
        - Optimizer: AdamW (lr=0.0005, weight_decay=1e-4)
        - Early stopping: Patience 15 epochs
        - Best epoch: 61 (Val Acc: 95.65%)
        """)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.success("""
        ✅ **Validation Passed**
        - No data leakage detected
        - No duplicate molecules across splits
        - 5-fold CV: 91.30% ± 0.91%
        - Performance within literature benchmarks
        """)
    
    # ========================================================================
    # ABOUT PAGE
    # ========================================================================
    
    elif page == "ℹ️ About":
        st.markdown('<div class="main-header">ℹ️ About OcuPredict</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">AI for ethical chemical safety testing</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="gradient-section">', unsafe_allow_html=True)
        st.markdown("### 🎯 Mission")
        st.markdown("""
        OcuPredict aims to **eliminate animal testing** in eye irritation assessment by providing
        accurate, instant predictions based on molecular structure alone. Using state-of-the-art
        Graph Neural Networks, we achieve **93% accuracy** while promoting ethical science.
        """)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 🌟 Why This Matters")
        
        impact_col1, impact_col2 = st.columns(2)
        
        with impact_col1:
            st.markdown("""
            **🐰 Ethical Impact:**
            - Eliminates Draize eye tests on rabbits
            - Supports 3Rs principle (Replace, Reduce, Refine)
            - Aligns with EU REACH regulations
            
            **⚡ Practical Benefits:**
            - Instant predictions (vs. weeks of testing)
            - Cost-effective screening
            - Scalable to thousands of compounds
            """)
        
        with impact_col2:
            st.markdown("""
            **🔬 Scientific Rigor:**
            - 93% test accuracy, 0.98 ROC-AUC
            - Validated with 5-fold cross-validation
            - No data leakage or overfitting
            
            **🏭 Industry Applications:**
            - Cosmetics formulation
            - Pharmaceutical development
            - Chemical safety assessment
            """)
        
        st.markdown("---")
        
        st.markdown("### 📚 How to Use")
        
        with st.expander("🔬 Single Prediction Mode"):
            st.markdown("""
            1. Navigate to the **Predict** page
            2. Enter a SMILES string or click an example button
            3. Click **Predict Irritation**
            4. Review results, risk factors, and molecular properties
            
            **Getting SMILES:**
            - [PubChem](https://pubchem.ncbi.nlm.nih.gov/)
            - [ChemSpider](http://www.chemspider.com/)
            - Draw molecules in chemical editors
            """)
        
        with st.expander("📊 Batch Prediction Mode"):
            st.markdown("""
            1. Prepare a CSV file with a 'SMILES' column
            2. Navigate to the **Batch** page
            3. Upload your CSV file
            4. Click **Run Batch Prediction**
            5. Download results with predictions and properties
            """)
        
        st.markdown("---")
        
        st.markdown("### ⚠️ Limitations")
        st.warning("""
        - Predictions based on structure only (not formulation effects)
        - Best for organic small molecules
        - Should be used as screening tool, not final determination
        - Novel chemical scaffolds may have lower confidence
        - Does not account for exposure conditions or concentrations
        """)
        
        st.markdown("---")
        
        st.markdown("### 👥 Credits")
        st.info("""
        **OcuPredict** - Developed for WAICY Competition
        
        Model trained on published eye irritation/corrosion data  
        Graph Neural Network implementation using PyTorch Geometric  
        Dataset: RSC Advances Eye Corrosion/Irritation (2,299 chemicals)
        """)

if __name__ == "__main__":
    main()