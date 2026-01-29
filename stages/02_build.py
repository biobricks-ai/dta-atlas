import pandas as pd
import os

def main():
    os.makedirs("brick", exist_ok=True)
    
    print("Loading data...")
    interactions = pd.read_parquet("download/interactions.parquet")
    drugs = pd.read_parquet("download/drugs.parquet")
    targets = pd.read_parquet("download/targets.parquet")
    
    # Merge
    print("Merging data...")
    # Interactions has drugbank_id, uniprot_id
    
    # Left join to keep all interactions
    df = interactions.merge(drugs, on="drugbank_id", how="left")
    df = df.merge(targets, on="uniprot_id", how="left")
    
    print("Merged shape:", df.shape)
    
    # Drop index column if exists
    if "__null_dask_index__" in df.columns:
        df = df.drop(columns=["__null_dask_index__"])
    
    # Rename columns to be more biobrick-standard?
    # Or just keep them and describe in metadata.
    # The columns like 'DeepDTA_kd' are specific.
    # I'll keep them.
    # Ensure 'smiles' is lowercase 'smiles' for consistency if possible, 
    # but columns.jsonld will map it.
    # drugs.parquet has 'drug_smiles'. I will rename to 'smiles'.
    
    df = df.rename(columns={"drug_smiles": "smiles", "fasta_sequence": "sequence"})
    
    # Save
    out_path = "brick/data.parquet"
    print(f"Saving to {out_path}...")
    df.to_parquet(out_path)
    
    print("Done.")

if __name__ == "__main__":
    main()
