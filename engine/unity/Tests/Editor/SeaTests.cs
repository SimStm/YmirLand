using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    /// <summary>Packed heights, JPEG pictures, and tiles of open sea with one sample where the others have eight.</summary>
    public class SeaTests
    {
        const int N=257, Few=33, Side=2*(N-1)+1;
        string folder; TerrainGrid grid;

        /// <summary>From 0 to 1, row 0 in the north: the sea floor in the north-west, land to the south-east. Bumps between
        /// the few samples, which only the full tiles have.</summary>
        static ushort Code(int x,int y) => (ushort)(8000+x*20+y*30+(x%8==4 || y%8==4?7:0));

        static byte[] Pack(ushort[] codes,int n)
        {
            var bytes=new byte[n*n*2];
            for(int y=0,k=0;y<n;y++) for(int x=0;x<n;x++,k++)
            {
                int west=x>0?codes[k-1]:0, north=y>0?codes[k-n]:0, both=x>0 && y>0?codes[k-n-1]:0;
                short step=(short)(codes[k]-west-north+both);
                ushort code=(ushort)((step<<1)^(step>>15));
                bytes[k]=(byte)code; bytes[n*n+k]=(byte)(code>>8);
            }
            var made=new MemoryStream();
            using(var stream=new DeflateStream(made,System.IO.Compression.CompressionLevel.Optimal,true)) stream.Write(bytes,0,bytes.Length);
            return made.ToArray();
        }

        [SetUp] public void Make()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            folder=Path.GetFullPath("Temp/sea"); Directory.CreateDirectory(folder+"/tiles");
            for(int r=0;r<2;r++) for(int c=0;c<2;c++)
            {
                bool sea=c==0 && r==0; int n=sea?Few:N, step=(N-1)/(n-1), m=sea?32:256;
                var codes=new ushort[n*n];
                for(int y=0;y<n;y++) for(int x=0;x<n;x++) codes[y*n+x]=Code(c*(N-1)+x*step,r*(N-1)+y*step);
                File.WriteAllBytes($"{folder}/tiles/{c}_{r}.r16z",Pack(codes,n));
                var picture=new Texture2D(m,m,TextureFormat.RGB24,false); File.WriteAllBytes($"{folder}/tiles/{c}_{r}.jpg",picture.EncodeToJPG(95)); UnityEngine.Object.DestroyImmediate(picture);
            }
            Describe(2);
        }

        void Describe(int version) => File.WriteAllText(folder+"/terrain.json",$"{{\"version\":{version},\"columns\":2,\"rows\":2,\"resolution\":{N},\"colorResolution\":256,\"tileSize\":512,\"originX\":0,\"originZ\":0,\"baseY\":-300,\"height\":1000,\"rowOrder\":\"north-to-south\",\"encoding\":\"uint16-differences-deflate\",\"picture\":\"jpg\",\"sea\":[\"0_0\"],\"seaResolution\":{Few},\"seaColorResolution\":32,\"frameId\":\"sea\"}}");

        [TearDown] public void Clean()
        {
            GridHistory.Testing=false;
            string made=grid?Path.GetDirectoryName(AssetDatabase.GetAssetPath(grid.tiles[0].terrainData)).Replace('\\','/'):null;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            if(made!=null) AssetDatabase.DeleteAsset(made);
            Directory.Delete(folder,true);
        }

        static int Of(TerrainGrid grid,int tile) => grid.tiles[tile].terrainData.heightmapResolution;

        [Test] public void EveryTileComesWithItsOwnSamples()
        {
            grid=TerrainImporter.Import(folder+"/terrain.json");
            Assert.AreEqual(new[]{Few,N,N,N},Enumerable.Range(0,4).Select(t=>Of(grid,t)).ToArray());
            Assert.AreEqual(N,grid.Samples);
            foreach(var tile in grid.tiles) Assert.AreEqual(new Vector3(512,1000,512),tile.terrainData.size);
            var land=grid.tiles[3].terrainData.GetHeights(0,0,N,N);
            for(int y=0;y<N;y+=5) for(int x=0;x<N;x+=5) Assert.AreEqual(Code(N-1+x,Side-1-y)/65535f,land[y,x],2f/65535);
            Assert.AreEqual(32,grid.tiles[0].terrainData.terrainLayers[0].diffuseTexture.width);
            StringAssert.EndsWith(".jpg",AssetDatabase.GetAssetPath(grid.tiles[3].terrainData.terrainLayers[0].diffuseTexture));
            // The borders meet at the samples both sides have, so there is nothing to weld and the sea stays small.
            Assert.AreEqual(0,GridHeights.Check(grid).open);
            Assert.AreEqual(0,GridHeights.Weld(grid,0));
            Assert.AreEqual(Few,Of(grid,0));
            // Unity joins only neighbours of the same resolution.
            Assert.IsNull(grid.tiles[0].rightNeighbor); Assert.AreEqual(grid.tiles[3],grid.tiles[2].rightNeighbor);
            StringAssert.Contains("1 of open sea with fewer",GridReport.Text(grid));
        }

        [Test] public void ASeaTileGetsAllItsSamplesWhenItsGroundChanges()
        {
            GridHistory.Testing=true;
            grid=TerrainImporter.Import(folder+"/terrain.json");
            var before=grid.tiles[0].terrainData.GetHeights(0,0,Few,Few);
            GridHeights.Move(grid,new[]{0,1,2,3},25,10);
            Assert.AreEqual(N,Of(grid,0)); Assert.AreEqual(new Vector3(512,1000,512),grid.tiles[0].terrainData.size);
            var after=grid.tiles[0].terrainData.GetHeights(0,0,N,N);
            for(int y=1;y<Few-1;y+=3) for(int x=1;x<Few-1;x+=3) Assert.AreEqual(before[y,x]+.025f,after[y*8,x*8],3f/65535);
            Assert.AreEqual(0,GridHeights.Check(grid).open);
            Undo.PerformUndo();
            Assert.AreEqual(Few,Of(grid,0)); Assert.AreEqual(new Vector3(512,1000,512),grid.tiles[0].terrainData.size);
            Assert.AreEqual(before[9,9],grid.tiles[0].terrainData.GetHeights(9,9,1,1)[0,0],2f/65535);
        }

        [Test] public void ChangingTheLandLeavesTheSeaAlone()
        {
            grid=TerrainImporter.Import(folder+"/terrain.json");
            GridHeights.Move(grid,new[]{3},25,50);
            Assert.AreEqual(Few,Of(grid,0)); Assert.AreEqual(0,GridHeights.Check(grid).open);
        }

        [Test] public void DamagedAndNewerPackagesAreRefusedInWords()
        {
            Describe(3);
            StringAssert.Contains("newer version",Assert.Throws<InvalidDataException>(()=>TerrainImporter.Import(folder+"/terrain.json")).Message);
            Describe(2);
            File.Copy(folder+"/tiles/1_1.r16z",folder+"/tiles/1_0.r16z",true);
            StringAssert.Contains("border",Assert.Throws<InvalidDataException>(()=>TerrainImporter.Import(folder+"/terrain.json")).Message);
        }
    }
}
