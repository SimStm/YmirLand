using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;
using UnityEditor;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;

namespace YmirLand.Tests
{
    /// <summary>Run with br.dev.sims.ymirland.importer in "testables" of the project manifest, in Unity 6 or newer.</summary>
    public class ShaderTests
    {
        static readonly string Shaders=YmirLand.Editor.Places.Package+"Shaders";

        // Unity starts URP and HDRP with the first picture. Before it, a material takes the passes of the Built-in pipeline.
        [OneTimeSetUp]
        public void StartThePipeline()
        {
            var eye=new GameObject("Eye").AddComponent<Camera>(); var picture=new RenderTexture(16,16,24);
            try { eye.targetTexture=picture; eye.Render(); }
            finally { eye.targetTexture=null; Object.DestroyImmediate(eye.gameObject); Object.DestroyImmediate(picture); }
        }

        // What follows the name are the options of the material.
        [Test]
        public void EveryPassCompiles([Values("Ymir/Surface","Ymir/Surface _TILE_CELLS _RELIEF","Ymir/Surface _TILE_BLEND _RELIEF _MASKMAP","Ymir/Surface _TILE_PIECES _MASKMAP","Ymir/Surface _GROUND_CONTACT","Ymir/Surface _GROUND_CONTACT _TILE_CELLS _RELIEF _MASKMAP",
            "Ymir/Terrain","Ymir/Terrain _RELIEF","Hidden/Ymir/Terrain (Add Pass)","Hidden/Ymir/Terrain (Add Pass) _RELIEF","Hidden/Ymir/Terrain (Base Map)")] string what)
        {
            var options=what.Split(' ').Where(p=>p.StartsWith("_")).ToArray(); string name=string.Join(" ",what.Split(' ').Where(p=>!p.StartsWith("_")));
            var shader=Shader.Find(name); Assert.IsNotNull(shader,name);
            var material=new Material(shader);
            foreach(string option in options) material.EnableKeyword(option);
            try
            {
                ShaderUtil.ClearShaderMessages(shader);
                Assert.Greater(material.passCount,0,"no part of the shader runs in this pipeline");
                var pipeline=GraphicsSettings.currentRenderPipeline;
                Assert.AreEqual(pipeline ? pipeline.renderPipelineShaderTag : "",material.GetTag("RenderPipeline",false,""),"the part of another pipeline is in use");
                for(int i=0;i<material.passCount;i++) ShaderUtil.CompilePass(material,i,true);
                Assert.IsEmpty(ShaderUtil.GetShaderMessages(shader).Where(m=>m.severity==ShaderCompilerMessageSeverity.Error).Select(m=>m.message+" "+m.file+":"+m.line));
            }
            finally { Object.DestroyImmediate(material); }
        }

        // These two draw by themselves and are the same in every pipeline.
        [Test]
        public void EveryPassOfTheBlendsCompiles([Values("Hidden/YmirLand/Seam","Hidden/YmirLand/Seam SEAM_MS SEAM_SOURCE_MS","Hidden/YmirLand/Seam SEAM_ARRAY","Hidden/YmirLand/Ground")] string what)
        {
            var words=what.Split(' '); var shader=Shader.Find(words[0]); Assert.IsNotNull(shader,words[0]);
            var material=new Material(shader); foreach(string word in words.Skip(1)) material.EnableKeyword(word);
            try
            {
                ShaderUtil.ClearShaderMessages(shader); Assert.IsTrue(shader.isSupported,"not supported here"); Assert.Greater(material.passCount,0);
                for(int i=0;i<material.passCount;i++) ShaderUtil.CompilePass(material,i,true);
                Assert.IsEmpty(ShaderUtil.GetShaderMessages(shader).Where(m=>m.severity==ShaderCompilerMessageSeverity.Error).Select(m=>m.message+" "+m.file+":"+m.line));
            }
            finally { Object.DestroyImmediate(material); }
        }

        [Test]
        public void EveryProgramUsesDxc()
        {
            foreach(var file in Directory.GetFiles(Path.GetFullPath(Shaders),"*.shader"))
                foreach(Match program in Regex.Matches(File.ReadAllText(file),@"(HLSL|CG)PROGRAM.*?END(HLSL|CG)",RegexOptions.Singleline))
                    StringAssert.Contains("#pragma use_dxc dx12 vulkan metal webgpu",program.Value,file);
        }

        [Test]
        public void SubGraphsFindTheirCode()
        {
            string folder=Shaders+"/Graphs", code=File.ReadAllText(Path.GetFullPath(folder+"/YmirSurfaceGraph.hlsl")), id=AssetDatabase.AssetPathToGUID(folder+"/YmirSurfaceGraph.hlsl");
            var files=Directory.GetFiles(Path.GetFullPath(folder),"*.shadersubgraph");
            Assert.GreaterOrEqual(files.Length,5);
            foreach(var file in files.Where(f=>File.ReadAllText(f).Contains(id)))
            {
                string name=Regex.Match(File.ReadAllText(file),"\"m_FunctionName\": \"(\\w+)\"").Groups[1].Value;
                StringAssert.Contains("void "+name+"_float(",code,file);
                StringAssert.Contains("void "+name+"_half(",code,file);
            }
            Assert.AreEqual(5,files.Count(f=>File.ReadAllText(f).Contains(id)));
            string contact=folder+"/YmirContactGraph.hlsl"; code=File.ReadAllText(Path.GetFullPath(contact));
            StringAssert.Contains(AssetDatabase.AssetPathToGUID(contact),File.ReadAllText(Path.GetFullPath(folder+"/Ymir Ground Contact.shadersubgraph")));
            StringAssert.Contains("void YmirGroundContact_float(",code); StringAssert.Contains("void YmirGroundContact_half(",code);
        }
    }
}
