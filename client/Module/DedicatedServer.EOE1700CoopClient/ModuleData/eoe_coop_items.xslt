<?xml version="1.0" encoding="utf-8"?>
<!-- EOE1700 Co-op Client Fix: grenade (bs_throwing_bomb) stack size 2 -> 8.
     Bannerlord applies this file to the merged Items XML of the modules loaded BEFORE this module
     (MBObjectManager.CreateMergedXmlFile). So this module must load AFTER Europe1700. -->
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="xml" indent="yes"/>
  <xsl:template match="@*|node()">
    <xsl:copy>
      <xsl:apply-templates select="@*|node()"/>
    </xsl:copy>
  </xsl:template>
  <xsl:template match="Item[@id='bs_throwing_bomb']/ItemComponent/Weapon/@stack_amount">
    <xsl:attribute name="stack_amount">8</xsl:attribute>
  </xsl:template>
</xsl:stylesheet>
